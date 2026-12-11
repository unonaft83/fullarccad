"""One history feature repeating a subtractive operation on its body's current tip."""
import FreeCAD as App
import Part

import model
import model_axis
import model_extents
import model_hole
from circular_pattern_values import checked_polar
from i18n import tr
from path_pattern_suppression_values import checked_instances


WORLD = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}


def eligible(seed):
    return bool(seed and seed.TypeId == 'Part::Cut' and
                any(getattr(seed, key, None) for key in ('FluxHole', 'FluxExtent', 'FluxExtrusion')))


def targets(seed):
    from browser import collect
    if not eligible(seed):
        return []
    return [tip for tip, _ in collect(seed.Document)[2].get(seed.Name, [])]


def on_branch(seed, target):
    from browser import solid_inputs
    pending, seen = [target], set()
    while pending:
        item = pending.pop()
        if item == seed:
            return True
        if item.Name not in seen:
            seen.add(item.Name)
            pending.extend(solid_inputs(item))
    return False


def moved(shape, pose):
    result = shape.copy()
    result.Placement = pose.multiply(result.Placement)
    return result


def cutter_for(seed, target, compute):
    if not seed.Base or not seed.Tool:
        raise ValueError(tr('The source cut is missing its base or tool.'))
    if getattr(seed, 'FluxExtent', False):
        values = model_extents.settings(seed)
        if values['extent'] == 'face':
            model_extents.plane(values['limit'], values['face_name'])
    if compute == 'identical':
        removed = model.world_shape(seed.Base).common(model.world_shape(seed.Tool))
        if not removed.Solids or removed.Volume <= 1e-9:
            raise ValueError(tr('The source operation removes no material.'))
        return lambda pose: moved(removed, pose)
    if compute != 'adjust':
        raise ValueError(tr('Select a compute mode.'))
    if getattr(seed, 'FluxHole', False):
        source, face = model_hole.source_face(seed)
        values = model_hole.tool_settings(seed.Tool)
        center, *axes = model_hole.placement_frame(source, face, values['u'], values['v'], values['stable_frame'])

        def hole(pose):
            frame = (pose.multVec(center), *(pose.Rotation.multVec(axis) for axis in axes))
            return model_hole.tool_shape(source, face, **values, frame=frame, target=target)
        return hole
    if getattr(seed, 'FluxExtent', False):
        values.pop('operation')
        values['target'] = target
        faces = model_extents.stored_faces(seed)
        normal = seed.Tool.SourceSketch.getGlobalPlacement().Rotation.multVec(App.Vector(0, 0, 1))
        return lambda pose: model_extents.tool_shape(
            [moved(face, pose) for face in faces], pose.Rotation.multVec(normal), **values)
    # A fixed-distance extrusion's unclipped tool already represents its full profile and travel.
    tool = model.world_shape(seed.Tool)
    return lambda pose: moved(tool, pose)


def shape(seed, target, count=3, angle=360, axis='Z', center=(0, 0, 0), reverse=False,
          suppressed_instances=(), axis_reference=None, axis_subelement='', compute='identical'):
    if not eligible(seed):
        raise ValueError(tr('Select an Extrude Cut or Hole in history.'))
    if not target or target.Document != seed.Document or not on_branch(seed, target):
        raise ValueError(tr('Select a target on the source operation’s branch.'))
    vector = WORLD.get(axis) if isinstance(axis, str) else axis
    count, angle, direction, origin = checked_polar(count, angle, vector, center, reverse)
    omitted = checked_instances(suppressed_instances, count)
    indices = [n for n in range(2, count + 1) if n not in omitted]
    index = indices[0] if indices else 1
    try:
        if axis_reference is not None:
            point, normal, _ = model_axis.validate(seed.Document, axis_reference, axis_subelement)
            origin, direction = tuple(point), tuple(-normal if reverse else normal)
        cutter = cutter_for(seed, target, compute)
        if 'Invalid' in seed.State or seed.Shape.isNull() or target.Shape.isNull() or not target.Shape.Solids:
            raise ValueError(tr('Repair the source operation and target body.'))
        result = model.world_shape(target)
        step = angle / (count if angle == 360 else count - 1)
        for index in indices:
            rotation = App.Rotation(App.Vector(*direction), step * (index - 1))
            pose = App.Placement(App.Vector(), rotation, App.Vector(*origin))
            result = result.cut(cutter(pose))
            if result.isNull() or not result.Solids:
                raise ValueError(tr('The cut would remove the entire target.'))
        result = result.removeSplitter()
        if not result.isValid():
            raise ValueError(tr('The pattern produces an invalid solid.'))
        return result
    except Exception as error:
        raise ValueError(tr('Instance %d: %s') % (index, error)) from error


def settings(obj):
    reference, elements = obj.AxisReference or (None, [])
    axis = obj.AxisKey if obj.AxisKey in WORLD else tuple(obj.Axis)
    return dict(axis=axis, center=tuple(obj.Center), reverse=bool(obj.Reversed), count=obj.NumberPolar,
                angle=obj.Angle.Value, suppressed_instances=list(obj.SuppressedInstances),
                axis_reference=reference, axis_subelement=elements[0] if elements else '', compute=str(obj.Compute))


def first_instance(obj):
    return next((n for n in range(2, obj.NumberPolar + 1) if n not in obj.SuppressedInstances), 1)


def invalidate(obj, message):
    if not obj.Shape.isNull():
        placement = App.Placement(obj.Placement)
        obj.Shape = Part.Shape()
        obj.Placement = placement
    if obj.Error != message:
        obj.Error = message


class OperationPattern:
    def execute(self, obj):
        try:
            values = settings(obj)
            if obj.UseReference and values['axis_reference'] is None:
                raise ValueError(tr('Instance %d: %s') % (first_instance(obj), tr('The axis reference is missing.')))
            out = Part.makeCompound([shape(obj.Seed, obj.FluxBodySource, **values)])
            out.Placement = obj.Placement
            obj.Shape = out
            obj.Error = ''
        except Exception as error:
            invalidate(obj, str(error))

    def dumps(self): return None
    def loads(self, state): pass


def create(doc, seed, target, count=3, angle=360, axis='Z', center=(0, 0, 0), reverse=False,
           suppressed_instances=(), axis_reference=None, axis_subelement='', compute='identical', existing=None):
    from model_point_loft import parents
    refs = [seed, target] + ([axis_reference] if axis_reference else [])
    if any(not item or item.Document != doc for item in refs):
        raise ValueError(tr('Select geometry in the same document.'))
    if existing and (existing.Document != doc or not getattr(existing, 'FluxOperationPattern', False) or
                     any(item == existing or existing in item.OutListRecursive for item in refs)):
        raise ValueError(tr('The pattern cannot depend on its own result.'))
    if not existing and target not in targets(seed):
        raise ValueError(tr('Select the current result of the source operation’s branch.'))
    vector = WORLD.get(axis) if isinstance(axis, str) else axis
    _, angle, unit, origin = checked_polar(count, angle, vector, center, reverse=False)
    omitted = checked_instances(suppressed_instances, count)
    if compute not in ('identical', 'adjust'):
        raise ValueError(tr('Select a compute mode.'))
    if axis_reference:
        model_axis.validate(doc, axis_reference, axis_subelement, existing)
    with model.transaction(doc, tr('Circular Feature Pattern')):
        obj = existing
        if obj is None:
            obj = doc.addObject('Part::FeaturePython', 'CircularFeaturePattern')
            obj.Label = tr('Circular Feature Pattern')
            for prop, name in (
                ('String', 'FluxPattern'), ('Bool', 'FluxOperationPattern'), ('LinkGlobal', 'Seed'),
                ('LinkGlobal', 'FluxBodySource'), ('Enumeration', 'Compute'), ('Integer', 'NumberPolar'),
                ('Angle', 'Angle'), ('Vector', 'Axis'), ('VectorDistance', 'Center'), ('String', 'AxisKey'),
                ('Bool', 'Reversed'), ('Bool', 'UseReference'), ('LinkSubGlobal', 'AxisReference'),
                ('IntegerList', 'SuppressedInstances'), ('LinkListGlobal', 'SourceContainers'), ('String', 'Error')
            ):
                obj.addProperty('App::Property' + prop, name, 'Pattern')
            obj.FluxPattern = 'circular'
            obj.FluxOperationPattern = True
            obj.Compute = ['identical', 'adjust']
            obj.Proxy = OperationPattern()
            obj.ViewObject.Proxy = 0
            for prop in ('FluxPattern', 'FluxOperationPattern', 'AxisKey', 'UseReference', 'SourceContainers'):
                obj.setEditorMode(prop, 2)
            obj.setEditorMode('Error', 1)
        obj.Seed, obj.FluxBodySource, obj.Compute = seed, target, compute
        obj.NumberPolar, obj.Angle = count, angle
        obj.AxisKey = axis if isinstance(axis, str) else 'vector'
        obj.Axis, obj.Center, obj.Reversed = App.Vector(*unit), App.Vector(*origin), reverse
        obj.AxisReference = (axis_reference, [axis_subelement]) if axis_reference else None
        obj.UseReference = axis_reference is not None
        obj.SuppressedInstances = list(omitted)
        obj.SourceContainers = parents(refs)
        obj.touch()
        doc.recompute()
        if obj.Error:
            raise ValueError(obj.Error)
        model.check(obj)
        for later in obj.InListRecursive:
            if 'Invalid' in later.State or getattr(later, 'Error', '') or (
                    hasattr(later, 'Shape') and (later.Shape.isNull() or not later.Shape.isValid())):
                raise ValueError(tr('A later feature could not recompute.'))
        if not existing:
            target.Visibility = False
            obj.Visibility = True
    return obj


class FailedInputObserver:
    def slotRecomputedDocument(self, doc):
        # FreeCAD skips dependents when an upstream proxy raises and can leave their old solids on screen.
        for failed in doc.Objects:
            if 'Invalid' not in failed.State:
                continue
            for obj in failed.InListRecursive:
                if not getattr(obj, 'FluxOperationPattern', False):
                    continue
                reason = tr('Repair the source operation and target body.')
                if getattr(obj.Seed, 'FluxExtent', False) and obj.Seed.Tool and obj.Seed.Tool.Extent == 'face':
                    limit, names = obj.Seed.Tool.Limit or (None, [])
                    try:
                        model_extents.plane(limit, names[0] if names else '')
                    except ValueError:
                        reason = tr('The end face is missing. Select it again.')
                invalidate(obj, tr('Instance %d: %s') % (first_instance(obj), reason))


if not hasattr(App, '_fullarc_operation_pattern_observer'):
    App._fullarc_operation_pattern_observer = FailedInputObserver()
    App.addDocumentObserver(App._fullarc_operation_pattern_observer)

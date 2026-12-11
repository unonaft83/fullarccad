"""Load the source workspace with FreeCAD's embedded Python and Qt bindings."""
import sys,builtins,weakref
_slot_cache=weakref.WeakValueDictionary()
def _fullarc_qt_slot(callback,spec=None):
    function=getattr(callback,'__func__',callback)
    if type(function).__name__!='cython_function_or_method':return callback
    try:return _slot_cache[callback]
    except KeyError:pass
    if spec is None:
        code=function.__code__
        if code is None:raise TypeError('Missing native callback signature: '+str(function))
        count=code.co_argcount-(getattr(callback,'__self__',None) is not None)
        required=count-len(function.__defaults__ or ())
        varargs=bool(code.co_flags & 4);keywords=bool(code.co_flags & 8)
    else:count,required,varargs,keywords=spec
    names=['a'+str(i) for i in range(count)]
    declaration=[name+('=_missing' if i>=required else '') for i,name in enumerate(names)]
    if varargs:declaration.append('*args')
    if keywords:declaration.append('**kwargs')
    namespace={'_callback':callback,'_missing':object()}
    tail=(',*args' if varargs else '')+(',**kwargs' if keywords else '')
    body='def invoke('+','.join(declaration)+'):\n    values=['+','.join(names)+']\n    while values and values[-1] is _missing:values.pop()\n    return _callback(*values'+tail+')'
    exec(body,namespace)
    wrapper=namespace['invoke'];_slot_cache[callback]=wrapper
    return wrapper
builtins._fullarc_qt_slot=_fullarc_qt_slot
import os
root = os.path.dirname(os.path.abspath(__file__))
def prioritize_workspace(root):
    normalized = os.path.normcase(os.path.realpath(root))
    sys.path[:] = [root] + [p for p in sys.path if p and os.path.normcase(os.path.realpath(p)) != normalized]
prioritize_workspace(root)
import i18n
if i18n.effective_language() != i18n.language():
    from importlib import reload
    reload(i18n)
import ribbon
import grid
import sketch_panel
import navigation
import navigation_cube
import model
import sketch_regions
import sketch_snap
import sketch_validation
import region_picker
import drag_move
import browser
import body_delete
import extrude_panel
import floating_panel
import model_edges
import edge_panel
import model_split
import split_panel
import model_combine
import combine_panel
import model_assembly
import assembly_panel
import model_taper
import model_extents
import extent_panel
import model_axis
import model_mirror
import model_features
import model_sections
import model_planes
import command_search
import feature_panel
import model_transform
import transform_panel
import model_scale_dimensions
import scale_dimensions_panel
import model_interference
import interference_panel
import model_plastic
import plastic_panel
import model_align
import align_panel
import model_mesh
import mesh_panel
import model_mesh_edit
import mesh_operations_panel
import model_thread
import model_hole
import hole_panel
import model_primitives
import primitive_panel
import model_path_pattern
import path_pattern_panel
import model_construction
import construction_panel
import model_construction_axis
import construction_axis_panel
import fluxcad
import parameters
import parameter_panel
import gltf_import
gltf_import.install()
fluxcad.start()

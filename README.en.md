[Русский](README.md) · **English**

![FullArcCAD for FreeCAD 26.3. A parametric enclosure with an 18 mm mounting boss](docs/images/fullarccad.png)

# FullArcCAD

FullArcCAD adds a Fusion 360–style ribbon workspace to FreeCAD. Sketch a profile, extrude a part, link dimensions with expressions and save the model as a standard FCStd document.

[![Download release](https://img.shields.io/github/v/release/unonaft83/fullarccad?label=FullArcCAD&color=007cba)](https://github.com/unonaft83/fullarccad/releases/latest) **[Download for Windows, macOS and Linux](https://github.com/unonaft83/fullarccad/releases/latest)** · [Changelog](CHANGELOG.md)

[Browse example models](source-runtime/examples) · [Watch the introduction](https://youtu.be/rxC4_jMuJPE)

## Install with Addon Manager

1. In FreeCAD 26.3, open **Edit → Preferences → Addon**.
2. Under **Custom repositories**, click the add button. Paste `https://github.com/unonaft83/fullarccad` into **Repository URL** and enter `addon-manager` in **Branch**. Confirm the entry and save your preferences.
3. Open **Tools → Addon Manager**. Refresh the list, search for **FullArcCAD** and click **Install**.
4. Restart FreeCAD and select **FullArcCAD** in the workbench selector.

### Install from a release ZIP

Extract the entire ZIP from Releases. In FreeCAD 26.3, open **Install-FullArcCAD.FCMacro** via **File → Open**, confirm the destination and restart FreeCAD. All three platforms use the same package, including the example models.

Once installed, choose **FullArcCAD** in FreeCAD’s workbench selector. Your current document stays open. Choose **Back to FreeCAD** to return to your previous workbench.

[Installation guide](packaging/INSTALL.md) · [FreeCAD 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

## In the 0.2.312 candidate

Click **Create Sketch** and choose the XY, XZ or YZ grid in the 3D view. On an existing part, click a planar face to sketch directly on it. The attached sketch follows the face when you change the part height.

| Part | A4 drawing | Static analysis |
| --- | --- | --- |
| ![Plate with a through hole](docs/benchmarks/release-0.2.312/mount.png) | [![Three projected views with dimensions 56 and Ø8](docs/benchmarks/release-0.2.312/sheet.png)](docs/benchmarks/release-0.2.312/Mount.pdf) | ![Von Mises stress on the cantilever](docs/benchmarks/release-0.2.312/static-stress.png) |
| STEP and STL after a dimension change | Dimensions after reopening the FCStd | Free-end displacement under a 10 N force |

[Windows and Linux test results](docs/benchmarks/release-0.2.312/README.md)

![FullArcCAD ribbon with a menu below each group of command icons](docs/images/ribbon.png)

Click **Modify** below the icons to open the full group menu. Available keys appear beside their commands, such as **F** for Fillet. Use **Search** (or press **S** in the 3D view) to find commands by name or group. Narrow windows show fewer shortcut icons. Groups that no longer fit are available under **More**.

FullArcCAD follows the FreeCAD language by default. Choose a workbench language in **Settings → Language**, then reopen the workbench. Core modeling commands support Russian with English fallback. For a one-off launch from an extracted folder, run the [source macro](source-runtime/FullArcCAD.FCMacro).

## Everyday workflows

Select an **Extrude Cut** or **Hole** in history and open **Create → Circular Pattern**. Quantity includes the original. On a stepped plate, **Identical** repeats the material removed by the seed. **Adjust** carries a through cut across the full local thickness. Double-click the pattern in history to edit it. [Ø80 flange example](docs/benchmarks/flange/operation-pattern)

- Right-click a sketch in the browser and choose a **Dependent operation** to reveal it in history. Right-click a history entry to inspect read-only outlines of its inputs and result. Use **⚠** to locate the first recompute error.
- Right-click a command in a group menu and choose **Pin to ribbon**. Wide windows show labels alongside icons and pins persist across restarts.
- **Cut** previews the retained target in blue and removed material in orange. An arrow indicates direction and a teal outline marks the end.
- Open **File → Projects** to browse a local folder, pin FCStd documents or restore a backup as a separate copy.

The flange benchmark covers an early dimension change and STEP/STL exchange. [Models and Fusion comparison](docs/benchmarks/flange/README.md)

## Try the enclosure on the cover

1. In the ribbon, choose **File → Open Example Working Copy… → Parametric plastic enclosure**. Choose a destination for your copy.
2. Open **Solid → Modify → Change Parameters** and set `BossHeight` to **18 mm**. The linked snap hook updates to **20 mm**.
3. Use **Undo**, then **Redo**. Save and reopen the FCStd file to inspect the linked dimensions.

| What to try next | Example or guide |
| --- | --- |
| Change the wall thickness of a hollow dome | [Hollow dome model](source-runtime/examples/dome/Hollow-dome-demo.FCStd) |
| Set the dimensions and position of ellipses in a sketch | [Positioned ellipses model](source-runtime/examples/ellipse/Positioned-ellipses-demo.FCStd) |
| Add ribs, bosses and snap hooks, then export a part to STEP | [Plastic enclosure models and guide](source-runtime/examples/plastic/README-en.md) |
| Unfold a sheet metal part and export the flat pattern to DXF | [Sheet metal scope and limitations](source-runtime/INDEPENDENT-SHEETMETAL.md) |

## Compatibility

The workbench and standalone source macro were tested on **Windows x64 with FreeCAD 26.3.0, Python 3.13.18 and Qt 6.11**. The regression check covers ribbon startup, document switching, sketch extrusion, STEP export and readback, parameter updates, Undo/Redo, FCStd save and reopen, restoring the FreeCAD UI and relaunching the macro. [Run the GUI smoke test](CONTRIBUTING.md#freecad-gui-smoke-test)

Startup loads the ribbon and modeling modules once. The translator keeps the English fallback and loads an additional catalog only for the selected language. Restoring the standard UI disconnects the workspace’s save and navigation handlers.

## Credits and license

This fork builds on the FullArcCAD 0.2.307 source release by [victriokook/fullarccad-downloads](https://github.com/victriokook/fullarccad-downloads). The project’s own code and assets use the MIT license. Earlier installers are available from the upstream project. [License](LICENSE) · [Licensing scope](OPEN-SOURCE.md) · [Third-party notices](source-runtime/THIRD_PARTY_NOTICES.md) · [Upstream binaries](https://github.com/victriokook/fullarccad-downloads/releases/tag/v0.2.307-native.mirror-combine.preview1)

[Русский](README.md) · **English**

![FullArcCAD for FreeCAD 26.3. A parametric enclosure with an 18 mm mounting boss](docs/images/fullarccad.png)

# FullArcCAD

FullArcCAD adds a Fusion 360–style ribbon workspace to FreeCAD. Sketch a profile, extrude a part, link dimensions with expressions and save the model as a standard FCStd document.

[Download source ZIP](https://github.com/unonaft83/fullarccad/archive/refs/heads/main.zip) · [Browse example models](source-runtime/examples) · [Watch the introduction](https://youtu.be/rxC4_jMuJPE)

## Open from FreeCAD

Once installed, choose **FullArcCAD** in FreeCAD’s workbench selector. Your current document stays open. Choose **Back to FreeCAD** to return to your previous workbench.

**Install on Windows with FreeCAD 26.3.** If you have Git, run this command once in PowerShell and restart FreeCAD.

```powershell
git clone https://github.com/unonaft83/fullarccad.git "$env:APPDATA\FreeCAD\v26-3\Mod\FullArcCAD"
```

**Install from a ZIP on any platform.** In **View → Panels → Python console**, run `App.getUserAppDataDir()` to find FreeCAD’s user data folder. Extract the source files into its `Mod/FullArcCAD` subfolder, with `InitGui.py` directly inside. Restart FreeCAD and select the workbench. [Download ZIP](https://github.com/unonaft83/fullarccad/archive/refs/heads/main.zip) · [Get FreeCAD 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

![FullArcCAD ribbon with a menu below each group of command icons](docs/images/ribbon.png)

Click **Modify** below the icons to open the full group menu. Available keys appear beside their commands, such as **F** for Fillet. Use **Search** (or press **S** in the 3D view) to find commands by name or group. Narrow windows show fewer shortcut icons. Groups that no longer fit are available under **More**.

A fresh FullArcCAD profile starts in English. Existing language choices are preserved. To change the language, open **Settings → Language**. For a one-off launch from an extracted folder, run the [source macro](source-runtime/FullArcCAD.FCMacro).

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

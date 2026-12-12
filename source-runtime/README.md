# FullArcCAD source

FullArcCAD is an open-source FreeCAD add-on with a Fusion 360–style modeling workflow. Project-managed code and assets are MIT licensed. See [LICENSE](../LICENSE) and [OPEN-SOURCE.md](../OPEN-SOURCE.md) for scope and third-party notices.

## Getting started

[Install the workbench with Addon Manager](../README.md). FullArcCAD initially follows the FreeCAD interface language.

For a one-off launch from the source checkout, open Macro → Macros, choose this folder as the macro directory, and run FullArcCAD.FCMacro. The source entry point has been tested on Windows x64 with FreeCAD 26.3.0 and its embedded Python 3.13.18. Choose Settings → Language and restart to switch the interface language.

## Sheet metal and language support

The source includes the independent sheet metal preview 41 implementation and the mirrored-body Combine fix. Newer independent sheet metal dialogs have Japanese/English text. The main interface has ten language catalogs. Known preview limits are described in [the sheet metal guide](INDEPENDENT-SHEETMETAL.md).

日本語 — FreeCADを別途インストールし、「マクロ → マクロ」でこのフォルダーを選び、FullArcCAD.FCMacroを実行してください。本体と独自アセットをMITライセンスで公開しています。第三者コードのライセンスと表示は各フォルダーに保持しています。

# История выпусков · Changelog

## 0.2.312 · 2026-12-12

### Установка

Распакуйте [ZIP версии 0.2.312](https://github.com/unonaft83/fullarccad/releases/download/v0.2.312/FullArcCAD-0.2.312-FreeCAD-workbench.zip) целиком и откройте **Install-FullArcCAD.FCMacro** в FreeCAD 26.3. Подтвердите путь, перезапустите FreeCAD и выберите верстак **FullArcCAD**. При обновлении с прежнего ZIP установщик сохраняет копию в `FullArcCAD-backups` вашего профиля. [Контрольная сумма SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.312/SHA256SUMS.txt)

Для установки текущего выпуска через **Менеджер дополнений** укажите пользовательский репозиторий `https://github.com/unonaft83/fullarccad` и ветку `addon-manager`. [Инструкция по установке и откату](https://github.com/unonaft83/fullarccad/blob/v0.2.312/packaging/INSTALL.md)

SHA-256 `ad6e63ed122dcd062f63a557c676d116f091b7d434835a33beb0b303afdbf4b7`

### Журнал изменений

- При создании эскиза выберите сетку XY, XZ, YZ или плоскую грань детали прямо в 3D-виде. Эскиз на грани сохраняет привязку при изменении размеров.
- **Расчёт → Статический анализ** создаёт исследование FreeCAD FEM для одного тела. Панель задаёт упругие свойства, закрепление и силу, запускает Gmsh и CalculiX и показывает перемещения и напряжения.
- Проекционные виды на чертеже A4 учитывают направление основного вида, включая вид сверху. Исправлено перекрытие кнопок ленты при масштабе 200%.

### Installation

Extract the complete [0.2.312 workbench ZIP](https://github.com/unonaft83/fullarccad/releases/download/v0.2.312/FullArcCAD-0.2.312-FreeCAD-workbench.zip) and open **Install-FullArcCAD.FCMacro** in FreeCAD 26.3. Confirm the location, restart FreeCAD and select the **FullArcCAD** workbench. When updating an older ZIP installation, the installer saves a copy under `FullArcCAD-backups` in your profile. [SHA-256 checksum](https://github.com/unonaft83/fullarccad/releases/download/v0.2.312/SHA256SUMS.txt)

For the current release through **Addon Manager**, add the custom repository `https://github.com/unonaft83/fullarccad` with branch `addon-manager`. [Installation and rollback](https://github.com/unonaft83/fullarccad/blob/v0.2.312/packaging/INSTALL.md)

SHA-256 `ad6e63ed122dcd062f63a557c676d116f091b7d434835a33beb0b303afdbf4b7`

### Changelog

- Start a sketch by clicking an XY, XZ or YZ grid or a planar face in the viewport. A face-attached sketch follows dimensional changes to its support.
- **Simulation → Static analysis** creates a native FreeCAD FEM study for a single solid. Set elastic properties, a fixed face and a force, run Gmsh and CalculiX, then inspect displacement or von Mises stress.
- Projected views on an A4 drawing follow the selected base orientation, including a top view. Ribbon buttons retain their spacing at 200% display scaling.

## 0.2.311 · 2026-12-11

### Установка

Для установки версии **0.2.311** распакуйте [ZIP верстака](https://github.com/unonaft83/fullarccad/releases/download/v0.2.311/FullArcCAD-0.2.311-FreeCAD-workbench.zip). В FreeCAD 26.3 откройте **Install-FullArcCAD.FCMacro**, подтвердите путь, перезапустите FreeCAD и выберите **FullArcCAD**. [SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.311/SHA256SUMS.txt) · [Обновление и откат](https://github.com/unonaft83/fullarccad/blob/v0.2.311/packaging/INSTALL.md)

Для установки текущей версии через **Addon Manager** добавьте пользовательский репозиторий `https://github.com/unonaft83/fullarccad` и укажите ветку `addon-manager`.

### Журнал изменений

- Круговой массив теперь принимает **вырез** или **отверстие** из истории. Выберите операцию и откройте **Создать → Круговой массив**. Двойной щелчок по массиву снова открывает его параметры.
- **Идентично** повторяет снятый материал. **Пересчитывать на месте** учитывает местную толщину и выбранную конечную плоскость. При выборе раннего выреза можно сохранить последующую обработку. [Пример на фланце](https://github.com/unonaft83/fullarccad/tree/v0.2.311/docs/benchmarks/flange/operation-pattern)

### Installation

To install **0.2.311**, extract the [workbench ZIP](https://github.com/unonaft83/fullarccad/releases/download/v0.2.311/FullArcCAD-0.2.311-FreeCAD-workbench.zip). Open **Install-FullArcCAD.FCMacro** in FreeCAD 26.3, confirm the destination, restart FreeCAD and select **FullArcCAD**. [SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.311/SHA256SUMS.txt) · [Upgrade and rollback](https://github.com/unonaft83/fullarccad/blob/v0.2.311/packaging/INSTALL.md)

To install the current version through **Addon Manager**, add `https://github.com/unonaft83/fullarccad` as a custom repository and select the `addon-manager` branch.

### Changelog

- Select an **Extrude Cut** or **Hole** in history, then choose **Create → Circular Pattern**. Double-click the resulting pattern to edit it.
- **Identical** repeats the removed material. **Adjust** evaluates each cut against the local thickness and referenced end plane. Selecting an earlier cut can preserve later features. [Flange example](https://github.com/unonaft83/fullarccad/tree/v0.2.311/docs/benchmarks/flange/operation-pattern)

## 0.2.310 · 2026-12-11

### Установка

Для установки версии **0.2.310** распакуйте [ZIP верстака](https://github.com/unonaft83/fullarccad/releases/download/v0.2.310/FullArcCAD-0.2.310-FreeCAD-workbench.zip). В FreeCAD 26.3 откройте **Install-FullArcCAD.FCMacro**, подтвердите путь, перезапустите FreeCAD и выберите **FullArcCAD**. [SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.310/SHA256SUMS.txt) · [Обновление и откат](https://github.com/unonaft83/fullarccad/blob/v0.2.310/packaging/INSTALL.md)

Для установки текущей версии через **Addon Manager** добавьте пользовательский репозиторий `https://github.com/unonaft83/fullarccad` и укажите ветку `addon-manager`.

### Журнал изменений

История показывает связи операций и первую ошибку пересчёта. Просмотр контура по шагам сохраняет видимость модели. Основные инструменты переведены на русский, поиск понимает названия команд на русском и английском. Лента сохраняет закрепления. Вырез показывает удаляемый материал, направление и конечный контур. Локальная панель проектов открывает резервные версии отдельными копиями.

### Installation

To install **0.2.310**, extract the [workbench ZIP](https://github.com/unonaft83/fullarccad/releases/download/v0.2.310/FullArcCAD-0.2.310-FreeCAD-workbench.zip). Open **Install-FullArcCAD.FCMacro** in FreeCAD 26.3, confirm the destination, restart FreeCAD and select **FullArcCAD**. [SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.310/SHA256SUMS.txt) · [Upgrade and rollback](https://github.com/unonaft83/fullarccad/blob/v0.2.310/packaging/INSTALL.md)

To install the current version through **Addon Manager**, add `https://github.com/unonaft83/fullarccad` as a custom repository and select the `addon-manager` branch.

### Changelog

Navigate feature dependencies, inspect a read-only feature outline and locate recompute errors. Pin commands to the responsive ribbon, preview removed material during a cut and open a backup as a separate file from the local Projects panel. Core modeling commands include Russian translations and bilingual search. [Addon Manager branch](https://github.com/unonaft83/fullarccad/tree/addon-manager) · [Flange benchmark](https://github.com/unonaft83/fullarccad/tree/v0.2.310/docs/benchmarks/flange)

## 0.2.309 · 2026-12-06

### Установка

[Скачать FullArcCAD для Windows, macOS и Linux](https://github.com/unonaft83/fullarccad/releases/download/v0.2.309/FullArcCAD-0.2.309-FreeCAD-workbench.zip) · [SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.309/SHA256SUMS.txt)

Нужен установленный FreeCAD 26.3. Распакуйте весь ZIP, откройте в FreeCAD файл **Install-FullArcCAD.FCMacro** и подтвердите путь. Перезапустите FreeCAD и выберите **FullArcCAD**. Если у вас уже есть этот верстак, сначала закройте FreeCAD и переместите старую папку за пределы `Mod`. [Установка, обновление и откат](https://github.com/unonaft83/fullarccad/blob/v0.2.309/packaging/INSTALL.md)

### Что изменилось

- Первый установочный выпуск форка. Один автономный пакет для трёх платформ содержит верстак, иконки и примеры моделей. Макрос определяет папку текущего профиля и сохраняет существующие установки.
- Верстак запускается из переключателя FreeCAD. В ленте в стиле Fusion меню **Modify** показывает названия команд и сочетания клавиш. Поиск открывается клавишей **S**, а в узком окне группы доступны через **More**.
- На Windows x64 проверены запуск в FreeCAD 26.3, выдавливание эскиза, обмен STEP, пересчёт параметров и повторное открытие FCStd. Проверка графического интерфейса на macOS и Linux пока не проводилась.

### Install

[Download for Windows, macOS and Linux](https://github.com/unonaft83/fullarccad/releases/download/v0.2.309/FullArcCAD-0.2.309-FreeCAD-workbench.zip) · [SHA-256](https://github.com/unonaft83/fullarccad/releases/download/v0.2.309/SHA256SUMS.txt)

Requires FreeCAD 26.3. Extract the entire ZIP, open **Install-FullArcCAD.FCMacro** in FreeCAD and confirm the path. Restart FreeCAD and select **FullArcCAD**. To upgrade, first close FreeCAD and move the old folder outside `Mod`. [Install, upgrade and roll back](https://github.com/unonaft83/fullarccad/blob/v0.2.309/packaging/INSTALL.md)

### Changes

- First installable release of the fork. One offline package includes the workbench, icons and example models for all three platforms. The installer finds the active profile and preserves existing installations.
- Launch from the FreeCAD workbench selector. The Fusion-style **Modify** menu lists commands and shortcuts. Press **S** to search, or open **More** to reach groups on narrow windows.
- Tested on Windows x64 with FreeCAD 26.3, including sketch extrusion, STEP exchange, parameter updates and FCStd reopening. GUI testing on macOS and Linux is still pending.

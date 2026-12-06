**Русский** · [English](README.en.md)

![FullArcCAD для FreeCAD 26.3. Параметрический корпус с высотой стойки 18 мм](docs/images/fullarccad.png)

# FullArcCAD

FullArcCAD добавляет в FreeCAD рабочее пространство с лентой инструментов в стиле Fusion 360. Можно начертить эскиз, выдавить деталь, связать размеры формулами и сохранить модель в обычном файле FCStd.

[Скачать исходники](https://github.com/unonaft83/fullarccad/archive/refs/heads/main.zip) · [Примеры моделей](source-runtime/examples) · [Видеообзор на английском](https://youtu.be/rxC4_jMuJPE)

## Запуск из FreeCAD

После установки выберите **FullArcCAD** в обычном переключателе верстаков FreeCAD. Открытый документ останется на экране. Кнопка **Back to FreeCAD** вернёт вас в предыдущий верстак.

**Установка для FreeCAD 26.3 на Windows.** Если у вас есть Git, один раз выполните в PowerShell и перезапустите FreeCAD.

```powershell
git clone https://github.com/unonaft83/fullarccad.git "$env:APPDATA\FreeCAD\v26-3\Mod\FullArcCAD"
```

**Установка из ZIP на любой платформе.** Откройте **Вид → Панели → Консоль Python** и выполните `App.getUserAppDataDir()`, чтобы узнать путь к каталогу данных FreeCAD. Распакуйте исходники в подпапку `Mod/FullArcCAD`, так чтобы файл `InitGui.py` оказался непосредственно в ней. Перезапустите FreeCAD и выберите верстак. [Скачать ZIP](https://github.com/unonaft83/fullarccad/archive/refs/heads/main.zip) · [Установить FreeCAD 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

![Лента FullArcCAD. Под иконками каждой группы расположено меню с полными названиями команд](docs/images/ribbon.png)

Нажмите **Modify**, чтобы открыть меню всей группы. Справа от команд указаны доступные клавиши, например **F** для скругления. Кнопка **Search** (клавиша **S** в 3D-виде) ищет команды по названию и группе. При сужении окна часть иконок скрывается, а группы, которые не помещаются, доступны через **More**.

На чистом профиле интерфейс FullArcCAD открывается на английском. Выбранный ранее язык сохраняется. Чтобы сменить его, откройте **Settings → Language**. Для разового запуска из распакованной папки доступен [исходный макрос](source-runtime/FullArcCAD.FCMacro).

## Попробуйте на модели с обложки

1. В ленте выберите **File → Open Example Working Copy… → Parametric plastic enclosure**. Укажите, куда сохранить рабочую копию.
2. Откройте **Solid → Modify → Change Parameters** и задайте `BossHeight` равным **18 мм**. Высота защёлки пересчитается до **20 мм**.
3. Примените **Undo**, затем **Redo**. Сохраните и снова откройте FCStd, чтобы проверить связанные размеры.

| Что попробовать дальше | Где посмотреть |
| --- | --- |
| Изменить толщину стенки полого купола | [Модель купола](source-runtime/examples/dome/Hollow-dome-demo.FCStd) |
| Задать размеры и положение эллипсов в эскизе | [Пример эскиза](source-runtime/examples/ellipse/Positioned-ellipses-demo.FCStd) |
| Добавить рёбра, стойки и защёлки, экспортировать деталь в STEP | [Модели корпусов и руководство](source-runtime/examples/plastic/README-en.md) |
| Получить развёртку листовой детали и экспортировать DXF | [Возможности и ограничения модуля листового металла](source-runtime/INDEPENDENT-SHEETMETAL.md) |

## Совместимость

Верстак и запуск из исходников проверены на **Windows x64, FreeCAD 26.3.0, Python 3.13.18 и Qt 6.11**. Регрессионная проверка охватывает открытие ленты, переключение документов, эскиз и выдавливание, экспорт и чтение STEP, пересчёт параметров, Undo/Redo, сохранение и открытие FCStd, возврат в предыдущий верстак и повторный запуск. [Как запустить проверку](CONTRIBUTING.md#freecad-gui-smoke-test)

При запуске лента и инструменты моделирования загружаются один раз. Переводчик держит английский словарь для подстановки и загружает дополнительный словарь только для выбранного языка. При возврате в обычный интерфейс обработчики сохранения и навигации отключаются.

## Авторы и лицензия

Форк основан на открытом выпуске FullArcCAD 0.2.307 проекта [victriokook/fullarccad-downloads](https://github.com/victriokook/fullarccad-downloads). Код и собственные ресурсы проекта распространяются по лицензии MIT. Ранее выпущенные установщики относятся к исходному проекту. [Лицензия](LICENSE) · [Область действия MIT](OPEN-SOURCE.md) · [Сторонние компоненты](source-runtime/THIRD_PARTY_NOTICES.md) · [Архив сборок автора](https://github.com/victriokook/fullarccad-downloads/releases/tag/v0.2.307-native.mirror-combine.preview1)

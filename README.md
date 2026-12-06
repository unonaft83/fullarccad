**Русский** · [English](README.en.md)

![FullArcCAD для FreeCAD 26.3. Параметрический корпус с высотой стойки 18 мм](docs/images/fullarccad.png)

# FullArcCAD

FullArcCAD добавляет в FreeCAD рабочее пространство с лентой инструментов в стиле Fusion 360. Можно начертить эскиз, выдавить деталь, связать размеры формулами и сохранить модель в обычном файле FCStd.

[Скачать исходники](https://github.com/unonaft83/fullarccad/archive/refs/heads/main.zip) · [Примеры моделей](source-runtime/examples) · [Видеообзор на английском](https://youtu.be/rxC4_jMuJPE)

## Запуск в FreeCAD 26.3

1. Установите [FreeCAD 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3) и распакуйте ZIP с исходниками.
2. В FreeCAD откройте **Макрос → Макросы** и выберите папку `source-runtime` в качестве каталога пользовательских макросов.
3. Выберите **FullArcCAD.FCMacro** и нажмите **Выполнить**. Макрос использует Python и Qt из комплекта FreeCAD.

![Лента FullArcCAD с инструментами эскиза, создания и редактирования тел](docs/images/ribbon.png)

При первом запуске интерфейс FullArcCAD открывается на японском. Чтобы перейти на английский, выберите **設定 → 表示言語 / Language → English**, сохраните работу и перезапустите FreeCAD с макросом. Вернуться к обычному интерфейсу в текущем сеансе можно через **Settings → Restore FreeCAD UI**.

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

Запуск из исходников проверен на **Windows x64, FreeCAD 26.3.0, Python 3.13.18 и Qt 6.11**. Регрессионная проверка охватывает открытие ленты, переключение документов, эскиз и выдавливание, экспорт и чтение STEP, пересчёт параметров, Undo/Redo, сохранение и открытие FCStd, возврат к интерфейсу FreeCAD и повторный запуск макроса. [Как запустить проверку](CONTRIBUTING.md#freecad-gui-smoke-test)

При запуске лента и инструменты моделирования загружаются один раз. Переводчик держит английский словарь для подстановки и загружает дополнительный словарь только для выбранного языка. При возврате в обычный интерфейс обработчики сохранения и навигации отключаются.

## Авторы и лицензия

Форк основан на открытом выпуске FullArcCAD 0.2.307 проекта [victriokook/fullarccad-downloads](https://github.com/victriokook/fullarccad-downloads). Код и собственные ресурсы проекта распространяются по лицензии MIT. Ранее выпущенные установщики относятся к исходному проекту. [Лицензия](LICENSE) · [Область действия MIT](OPEN-SOURCE.md) · [Сторонние компоненты](source-runtime/THIRD_PARTY_NOTICES.md) · [Архив сборок автора](https://github.com/victriokook/fullarccad-downloads/releases/tag/v0.2.307-native.mirror-combine.preview1)

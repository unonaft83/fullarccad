# Фланец с массивом операций · Circular feature pattern

Выберите в истории **First bolt-hole cut** и откройте **Создать → Круговой массив**. В качестве цели оставьте **Upper boss chamfer 1 mm**, выберите Z и четыре позиции на 360°. В приложенном FCStd массив уже построен. Двойной щелчок по **Four bolt-hole operations, PCD 60** открывает его параметры.

| Толщина основания | Высота | Объём в обоих режимах | Контроль отверстий |
| --- | --- | --- | --- |
| 8 мм | 20 мм | 45 183,432741 мм³ | 5 сквозных |
| 10 мм | 22 мм | 54 382,016031 мм³ | 5 сквозных |
| 8 мм | 20 мм | 45 183,432741 мм³ | 5 сквозных |

Тест проверяет пустоту каждого канала цилиндром по всей глубине. После повторного открытия FCStd количество изменено 4 → 6 → 4. На финальном фланце одно валидное замкнутое тело. Сравнение опубликованного STEP с Fusion в исходных координатах дало **0,000000 мм³** в каждом направлении при допуске 0,001 мм³. [Сценарий панели](../../../../tests/operation_pattern_smoke.FCMacro) · [Отверстие, опорная ось, конечная плоскость и прежний массив тел](../../../../tests/pattern_references.FCMacro)

### Независимая реконструкция

При локальном отборе просмотрены миниатюры 20 F3D, счётчики геометрических сущностей 31 STEP и заголовки 54 бинарных STL. Два агента получили общий обмер детали и независимо начали с пустого документа. Они построили исходный вырез и 16 позиций массива, затем добавили асимметричные элементы. Готовые STEP наложены на исходное тело без совмещения вручную.

| Метрика | FullArcCAD | Autodesk Fusion |
| --- | ---: | ---: |
| Формообразующие операции, включая массив | 8 | 7 |
| Эскизы | 7 | 6 |
| Тела / грани после обмена STEP | 1 / 112 | 1 / 112 |
| Наибольшее расхождение границ габарита, мм | 0,000000267 | 0,000000267 |
| Наибольшее расстояние до поверхности на двусторонней выборке, мм | 0,00003034 | 0,000004 |
| Оценка объёма симметрической разности по сечениям, % эталона | 0,00008084% | 0,00006422% |

Допуски составляли 0,02 мм по габариту и 0,1% по симметрической разности. Для оценки объёма сравнили плоские контуры на четырёх призматических интервалах высоты и умножили площади несовпадения на высоту интервалов. В нижнем профиле отдельно проверили каждый из 16 секторов. При уменьшении хордового допуска с 0,0001 до 0,00000625 мм изменение оценки составило менее 0,0007 процентного пункта для каждой модели. Прямые трёхмерные булевы операции на почти совпадающих поверхностях дали значения, чувствительные к допускам ядра.

В Fusion агент создавал операции через API, объединив два верхних контура в одном выдавливании. В FullArcCAD агент создавал эскизы через API, подтверждал выдавливания в панели Qt и вызвал команду массива через Python. На публичном фланце отдельно проверен весь путь через историю и панель FullArcCAD. Эти испытания измеряют геометрию и редактируемость. Скорость ручной работы не измерялась.

### English

The [native FreeCAD document](flange.FCStd) was built independently with FullArcCAD in FreeCAD 26.3. Its early through cut drives a four-position circular operation pattern on the later, chamfered body. The pattern is one history object. The file is saved with an 8 mm disc, four positions, and Identical compute. The [STEP export](flange.step) includes the resulting single solid.

The GUI regression exercised Identical and Adjust at disc thicknesses 8, 10, and 8 mm, pattern Undo and Redo, and a count edit from four to six and back after reopening the native file. Both STEP Boolean differences against the [independent Fusion export](../fusion/flange.step) are below 0.00001 mm³.

On a separate stepped test body, a reverse 180° partial pattern omitted its second position. Identical transferred the original 8 mm removal and left material at Z = 10 mm in the thicker 12 mm portion. Adjust recomputed the through cut and cleared the same positions through the full local thickness.

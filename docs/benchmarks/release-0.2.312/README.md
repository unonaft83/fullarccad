# FullArcCAD 0.2.312 · Проверка кандидата / Candidate checks

При первом ручном проходе пользователь нажал **Эскиз**, увидел одну сетку и не смог выбрать плоскость. На том же шаге в обновлённом кандидате видны три подписанные сетки. GUI-регрессия щёлкает каждую из них, затем выбирает грань блока и проверяет перенос эскиза после изменения высоты с 8 до 12 мм. [Снимок 3D-вида](sketch-planes.png)

В изолированных профилях Windows и Ubuntu проверены ZIP, обновление с 0.2.311 и установка локального экспорта через штатный Addon Manager. При масштабе 200% тест выбирает грань, чертит отрезок мышью и открывает сохранённый эскиз. В обеих ОС PrusaSlicer 2.9.4 сформировал G-code из STL, экспортированного на этой же платформе.

Для решения о выпуске остаются повторный проход автора замечания и независимый проход человека с опытом Fusion. Установка опубликованной ветки с GitHub проверяется после её обновления.

| FreeCAD 26.3.0 x86-64 | Windows | Ubuntu 26.04.1 LTS, WSL2 + Xvfb |
| --- | ---: | ---: |
| Gmsh / CalculiX | 4.15.2 / 2.23 | 4.15.2 / 2.23 |
| Средний прогиб торца / Mean tip displacement, 10 N, 2 mm mesh | 0.15908 mm | 0.15909 mm |
| Изменение при сгущении 3 → 2 мм / Mesh refinement | < 0.1% | < 0.1% |
| Удвоение силы / Displacement at 20 N | 0.31816 mm | 0.31817 mm |

В расчёте использована консоль 100 × 10 × 5 мм, E = 200 000 МПа, ν = 0,3. Один торец закреплён, на другом распределена сила вдоль толщины 5 мм. По балочной теории прогиб равен 0,160 мм. После открытия FCStd и повторного расчёта при тех же исходных данных прогиб воспроизвёлся. Файлы измерений включают число узлов торца и максимальное напряжение. [Windows](windows.json) · [Linux](linux.json)

The drawing check starts with a 50 mm plate and a Ø6 hole. It changes the early dimensions to 56 mm and Ø8, then reopens the FCStd, reads both associative dimensions and exports A4. STEP reimports as one valid solid. PrusaSlicer 2.9.4 read the resulting STL as one closed part measuring 56 × 25 × 6 mm and generated G-code. [A4 PDF](Mount.pdf)

Макросы строят простые контрольные тела через API. Для листа, проекций, размеров и первого расчёта они вызывают команды интерфейса. Грани и рёбра в этих двух сценариях подаются через штатный API выделения. Сгущение сетки и удвоение силы выполняются программно. Ручной проход пользователя регистрируется отдельно.

The native workbench checks run in isolated profiles. See the test scripts for the exact GUI actions, API calls and tolerances. [Drawing](../../../tests/drawing_workflow.FCMacro) · [FEM](../../../tests/static_study_smoke.FCMacro) · [Sketch support](../../../tests/sketch_support_smoke.FCMacro) · [Installation and reproduction](../../../CONTRIBUTING.md)

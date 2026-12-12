# FullArcCAD · FreeCAD 26.3

## Русский

### Addon Manager

1. В FreeCAD 26.3 откройте **Правка → Настройки → Менеджер дополнений**.
2. В разделе **Пользовательские репозитории** нажмите кнопку добавления. В поле **URL репозитория** вставьте `https://github.com/unonaft83/fullarccad`, а в поле **Ветка** введите `addon-manager`. Подтвердите добавление и сохраните настройки.
3. Откройте **Инструменты → Менеджер дополнений**. Обновите список, найдите **FullArcCAD** и нажмите **Установить**.
4. Перезапустите FreeCAD и выберите **FullArcCAD** в списке верстаков.

### Установка из ZIP

1. Распакуйте **весь ZIP** в папку загрузок. Макрос `Install-FullArcCAD.FCMacro` и папка `FullArcCAD` должны лежать рядом.
2. Откройте макрос через **Файл → Открыть** в FreeCAD 26.3. Если открылся редактор, нажмите **Выполнить макрос**. Подтвердите предложенный путь.
3. Перезапустите FreeCAD и выберите **FullArcCAD** в списке верстаков.

**Ручная установка.** В консоли Python FreeCAD выполните `App.getUserAppDataDir()`. Создайте в показанном каталоге папку `Mod`, если её ещё нет. Скопируйте туда папку `FullArcCAD` целиком. Получится `Mod/FullArcCAD/InitGui.py`.

**Обновление и откат.** Для обновления прежнего ZIP выполните макрос из нового архива. Он предложит сохранить старую папку в `FullArcCAD-backups` в вашем профиле и после установки покажет путь к копии. Перезапустите FreeCAD. Для отката закройте FreeCAD, переместите новую папку из `Mod` и верните сохранённую папку `FullArcCAD` на её место. Установки из Addon Manager обновляйте через менеджер дополнений.

**Удаление.** Закройте FreeCAD и переместите `Mod/FullArcCAD` из профиля. Сохраните свои модели, если они лежат внутри этой папки.

## English

### Addon Manager

1. In FreeCAD 26.3, open **Edit → Preferences → Addon**.
2. Under **Custom repositories**, click the add button. Paste `https://github.com/unonaft83/fullarccad` into **Repository URL** and enter `addon-manager` in **Branch**. Confirm the entry and save your preferences.
3. Open **Tools → Addon Manager**. Refresh the list, search for **FullArcCAD** and click **Install**.
4. Restart FreeCAD and select **FullArcCAD** in the workbench selector.

### Install from a ZIP

1. Extract the **entire ZIP** into your downloads folder. Keep `Install-FullArcCAD.FCMacro` next to the `FullArcCAD` folder.
2. In FreeCAD 26.3, choose **File → Open** and select the installer macro. If the editor opens, click **Execute macro**. Confirm the destination shown.
3. Restart FreeCAD and select **FullArcCAD** in the workbench selector.

**Manual install.** Run `App.getUserAppDataDir()` in the FreeCAD Python console. Create a `Mod` folder in that directory if needed. Copy the entire `FullArcCAD` folder there so the entry point is `Mod/FullArcCAD/InitGui.py`.

**Upgrade and rollback.** To update a ZIP installation, run the installer from the new archive. It offers to back up the existing folder under `FullArcCAD-backups` in your profile and shows the backup path after installation. Restart FreeCAD. To roll back, close FreeCAD, move the new folder out of `Mod` and return the saved `FullArcCAD` folder to its original location. Update Addon Manager installations through Addon Manager.

**Uninstall.** Close FreeCAD and move `Mod/FullArcCAD` out of the profile. Keep any models you saved inside that folder.

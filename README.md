# Rename Tool V4.0

A Maya utility for batch-renaming transforms with prefixes, suffixes, and search-and-replace tools.

## Screenshot

<img src="rename_tool/images/RenameToolV4.0.png" alt="Rename Tool V4.0 interface" width="360">

## Features

- Rename selected transforms with optional sequential numbering.
- Add, read, or remove prefixes and suffixes, including a second suffix.
- Use quick prefix and suffix buttons, plus additional suffixes.
- Preserve existing suffixes when renaming.
- Choose prefix-first or name-first naming order.
- Search and replace names in the selection, hierarchy, or entire scene.
- Preview the resulting name before applying changes.

## Requirements

- Autodesk Maya 2026 or 2027

## Installation

1. Extract the `Tool_Rename` folder from the ZIP file.
2. Open Autodesk Maya.
3. Drag `install_rename.py` into the Maya viewport.
4. The tool will be copied to Maya's user scripts folder, and a button will be added to the currently selected shelf.
5. Click the **Rename** shelf button to open the tool.

### Updating

After updating the source files, run the installer again and restart Maya to load the updated installed copy and clear cached Python modules.

## Run from the Script Editor

```python
import RenameTool_Launcher
RenameTool_Launcher.launch()
```

## Project Structure

```text
rename_tool/
    __init__.py
    constants.py
    core.py
    launcher.py
    styles.py
    ui.py
    utils.py

RenameTool_Launcher.py
    Standalone launcher

install_rename.py
    Drag-and-drop installer for Maya
```

## Author

[JaimeBM](https://github.com/JBMOL)

## License

[MIT](LICENSE)

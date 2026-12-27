# Isert STEP Add-in for Autodesk Fusion 360

A Fusion 360 add-in that enables users to import STEP files directly into their designs.

## Features

- **File Browser Dialog**: Easy-to-use file selection dialog to browse and select STEP files
- **Multi-format Support**: Supports `.step`, `.STEP`, `.stp`, and `.STP` file extensions
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Debug Logging**: Detailed logging for troubleshooting (when DEBUG mode is enabled)

## Installation

1. This add-in is located in the Autodesk Fusion 360 add-in directory:

   ```
   %AppData%\Autodesk\Autodesk Fusion 360\API\AddIns\InsertSTEP
   ```

2. The add-in will be automatically loaded by Fusion 360 on startup (when enabled)

## Usage

1. **Launch the Command**:

   - Open Autodesk Fusion 360
   - Look for the "Insert STEP" button in the **INSERT** Toolbar Panel
   - Click the button to open the import dialog

2. **Select a File**:

   - Browse your computer to locate the STEP file you want to insert
   - Select the file and confirm

3. **Insert**:
   - Click **OK** to insert the STEP file into your active design
   - The file will be inserted as a component in your design

## Configuration

Edit [config.py](config.py) to customize:

- `DEBUG`: Set to `True` for verbose logging (useful for development), `False` for production
- `COMPANY_NAME`: Used as part of the unique internal names for UI elements
- `ADDIN_NAME`: The name of the add-in

## Project Structure

```
Import .step/
├── README.md                         # This file
├── config.py                         # Configuration settings
├── InsertSTEP.py                     # Main entry point
├── InsertSTEP.manifest               # Add-in manifest
├── commands/
│   ├── __init__.py                   # Command loader
│   └── commandDialog/
│       ├── __init__.py
│       ├── entry.py                  # Insert command implementation
│       └── resources/                # Icon and resources
└── lib/
    └── fusionAddInUtils/
        ├── __init__.py
        ├── event_utils.py            # Event handler utilities
        └── general_utils.py          # General utilities (import_step_file function)
```

## Key Components

### [commandDialog/entry.py](commands/commandDialog/entry.py)

The main command that handles the STEP file import:

- Creates the file dialog UI
- Validates user input
- Calls the import utility function

### [lib/fusionAddInUtils/general_utils.py](lib/fusionAddInUtils/general_utils.py)

Contains the `import_step_file()` function that:

- Validates the file exists
- Gets the active design
- Uses Fusion's ImportManager to import the STEP file
- Provides error handling and logging

## Requirements

- Autodesk Fusion 360
- Python 3.8+ (included with Fusion 360)
- Active Fusion 360 design to import into

## Troubleshooting

### "No active document" or "No active design" errors

- Ensure you have Fusion 360 open with an active design
- Create a new design if needed

### File not found error

- Verify the file path and that the file exists
- Check file permissions

### Import fails silently

- Enable DEBUG mode in [config.py](config.py)
- Check the Text Command window in Fusion 360 (View > Palettes > Text Commands) for error details
- Verify the STEP file is valid and not corrupted

## Author

Erin Newman

## Support

For issues or feature requests, consult the Autodesk Fusion 360 API documentation:
https://help.autodesk.com/view/fusion360/ENU/?contextId=API_Reference

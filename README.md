# Insert STEP Add-in for Autodesk Fusion

Inserts a STEP file (`.step` or `.stp`) into the active design as a component.

## Installation

1. Copy this folder to the Fusion add-ins directory:

   ```
   %AppData%\Autodesk\Autodesk Fusion 360\API\AddIns\InsertSTEP
   ```

2. In Fusion, open **Utilities > Scripts and Add-Ins** and run **InsertSTEP**. It is set to run on startup.

## Usage

1. Open or create a design.
2. Click **Insert STEP** in the **Insert** or **Assemble** panel of the Design workspace.
3. Select a STEP file. It is inserted, and the view changes to home, zoomed to fit the whole model.
4. Drag the triad or type values to position the component, or leave it where it is, then click **OK**.

**Cancel** leaves the component where it was inserted. Use Undo to remove it.

## Troubleshooting

If something goes wrong, set `DEBUG = True` in [config.py](config.py), restart the add-in and check the
Text Commands window in Fusion for details.

## Project Structure

```
InsertSTEP/
├── InsertSTEP.py              # Add-in entry point
├── InsertSTEP.manifest
├── config.py                  # Debug flag and names used in command IDs
├── commands/
│   └── InsertSTEP/
│       ├── entry.py           # Toolbar button, file selection, import, home view
│       ├── position.py        # Dialog for positioning the inserted component
│       └── resources/         # Icons
└── lib/
    └── fusionAddInUtils/      # Autodesk event and logging helpers
```

## Author

Erin Newman

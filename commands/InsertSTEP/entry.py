import os

import adsk.core
import adsk.fusion

from . import position
from ...lib import fusionAddInUtils as futil
from ... import config

app = adsk.core.Application.get()
ui = app.userInterface

CMD_ID = f'{config.COMPANY_NAME}_{config.ADDIN_NAME_SANITIZED}_cmdDialog'
CMD_NAME = 'Insert STEP'
CMD_DESCRIPTION = 'Insert a STEP file into the active design'
ICON_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', '')

WORKSPACE_ID = 'FusionSolidEnvironment'

# Panels that get a button: (panel ID, command to sit beside or '', promoted to toolbar)
PANELS = [
    ('InsertPanel', 'TSplineImportCommand', True),
    ('AssemblePanel', '', False),
]

# Keeps references to the event handlers so they are not garbage collected.
local_handlers = []


def start():
    """Create the command and add its buttons. Called when the add-in is run."""
    # Clear anything left behind if a previous session did not stop cleanly.
    stop()

    cmd_def = ui.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, CMD_DESCRIPTION, ICON_FOLDER)
    futil.add_handler(cmd_def.commandCreated, command_created)
    position.start()

    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    for panel_id, beside_id, is_promoted in PANELS:
        panel = workspace.toolbarPanels.itemById(panel_id)
        if not panel:
            futil.log(f'Panel {panel_id} not found', adsk.core.LogLevels.WarningLogLevel, True)
            continue
        control = panel.controls.addCommand(cmd_def, beside_id, False)
        control.isPromoted = is_promoted


def stop():
    """Remove the buttons and the command. Called when the add-in is stopped."""
    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    for panel_id, _, _ in PANELS:
        panel = workspace.toolbarPanels.itemById(panel_id)
        control = panel.controls.itemById(CMD_ID) if panel else None
        if control:
            control.deleteMe()

    cmd_def = ui.commandDefinitions.itemById(CMD_ID)
    if cmd_def:
        cmd_def.deleteMe()

    position.stop()


def command_created(args: adsk.core.CommandCreatedEventArgs):
    # The command has no inputs, so Fusion goes straight to the execute event.
    futil.add_handler(args.command.execute, command_execute, local_handlers=local_handlers)
    futil.add_handler(args.command.destroy, command_destroy, local_handlers=local_handlers)


def command_execute(args: adsk.core.CommandEventArgs):
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Open or create a design before inserting a STEP file.', CMD_NAME)
            return

        file_path = select_step_file()
        if not file_path:
            return

        occurrence = import_step(file_path, design.rootComponent)
        if not occurrence:
            ui.messageBox(f'No component was inserted from:\n{file_path}', CMD_NAME)
            return

        show_home_view()
        position.run(occurrence)
    except Exception:
        futil.handle_error(CMD_NAME, show_message_box=True)


def command_destroy(args: adsk.core.CommandEventArgs):
    local_handlers.clear()


def select_step_file() -> str:
    """Ask the user for a STEP file. Returns an empty string if they cancel."""
    dialog = ui.createFileDialog()
    dialog.isMultiSelectEnabled = False
    dialog.title = 'Select STEP File to Insert'
    dialog.filter = 'STEP files (*.step;*.stp);;All files (*.*)'
    if dialog.showOpen() != adsk.core.DialogResults.DialogOK:
        return ''
    return dialog.filename


def import_step(file_path: str, root: adsk.fusion.Component):
    """Import the file into root. Returns the new occurrence, or None if nothing was added."""
    count_before = root.occurrences.count
    options = app.importManager.createSTEPImportOptions(file_path)
    app.importManager.importToTarget(options, root)
    adsk.doEvents()

    if root.occurrences.count <= count_before:
        return None
    return root.occurrences.item(root.occurrences.count - 1)


def show_home_view():
    """Switch to the home view, zoomed so that the whole model is visible."""
    viewport = app.activeViewport
    # No transition: an animation still in progress could override the fit.
    viewport.goHome(False)
    viewport.fit()

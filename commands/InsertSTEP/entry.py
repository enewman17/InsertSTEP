import adsk.core
import os
from ...lib import fusionAddInUtils as futil
from ... import config
app = adsk.core.Application.get()
ui = app.userInterface


# TODO *** Specify the command identity information. ***
CMD_ID = f'{config.COMPANY_NAME}_{config.ADDIN_NAME_SANITIZED}_cmdDialog'
CMD_NAME = 'Insert STEP'
CMD_Description = 'Insert a STEP file into the active design'

# Specify that the command will be promoted to the panel.
IS_PROMOTED = True

# TODO *** Define the location where the command button will be created. ***
# This is done by specifying the workspace, the tab, and the panel, and the 
# command it will be inserted beside. Not providing the command to position it
# will insert it at the end.
WORKSPACE_ID = 'FusionSolidEnvironment'
PANEL_ID = 'InsertPanel'
COMMAND_BESIDE_ID = 'TSplineImportCommand'

# Resource location for command icons, here we assume a sub folder in this directory named "resources".
ICON_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', '')

# Local list of event handlers used to maintain a reference so
# they are not released and garbage collected.
local_handlers = []


# Executed when add-in is run.
def start():
    try:
        # Create a command Definition.
        cmd_def = ui.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, CMD_Description, ICON_FOLDER)

        # Define an event handler for the command created event. It will be called when the button is clicked.
        futil.add_handler(cmd_def.commandCreated, command_created)

        # ******** Add a button into the UI so the user can run the command. ********
        # Get the target workspace the button will be created in.
        workspace = ui.workspaces.itemById(WORKSPACE_ID)

        # Add to InsertPanel
        try:
            panel = workspace.toolbarPanels.itemById(PANEL_ID)
            if panel:
                if COMMAND_BESIDE_ID:
                    control = panel.controls.addCommand(cmd_def, COMMAND_BESIDE_ID, False)
                else:
                    control = panel.controls.addCommand(cmd_def)
                # Specify if the command is promoted to the main toolbar. 
                control.isPromoted = IS_PROMOTED
                futil.log(f'{CMD_NAME} added to {PANEL_ID}', force_console=True)
            else:
                futil.log(f'Panel {PANEL_ID} not found', adsk.core.LogLevels.WarningLogLevel, True)
        except Exception as e:
            futil.log(f'Error adding command to {PANEL_ID}: {str(e)}', adsk.core.LogLevels.WarningLogLevel, True)

        # Add to AssemblePanel for Assembly workspace compatibility
        try:
            assemble_panel = workspace.toolbarPanels.itemById('AssemblePanel')
            if assemble_panel:
                assemble_panel.controls.addCommand(cmd_def)
                futil.log(f'{CMD_NAME} added to AssemblePanel', force_console=True)
        except Exception as e:
            futil.log(f'Error adding command to AssemblePanel: {str(e)}', adsk.core.LogLevels.WarningLogLevel, True)
            
    except Exception as e:
        futil.handle_error(f'Error in start(): {str(e)}', show_message_box=True)
        futil.log(f'Error in start: {str(e)}', adsk.core.LogLevels.ErrorLogLevel, True)




# Executed when add-in is stopped.
def stop():
    try:
        # Get the various UI elements for this command
        workspace = ui.workspaces.itemById(WORKSPACE_ID)
        command_definition = ui.commandDefinitions.itemById(CMD_ID)

        # Remove from InsertPanel
        try:
            panel = workspace.toolbarPanels.itemById(PANEL_ID)
            if panel:
                command_control = panel.controls.itemById(CMD_ID)
                if command_control:
                    command_control.deleteMe()
                    futil.log(f'{CMD_NAME} removed from {PANEL_ID}')
        except Exception as e:
            futil.log(f'Error removing command from {PANEL_ID}: {str(e)}', adsk.core.LogLevels.WarningLogLevel)

        # Remove from AssemblePanel
        try:
            assemble_panel = workspace.toolbarPanels.itemById('AssemblePanel')
            if assemble_panel:
                assemble_control = assemble_panel.controls.itemById(CMD_ID)
                if assemble_control:
                    assemble_control.deleteMe()
                    futil.log(f'{CMD_NAME} removed from AssemblePanel')
        except Exception as e:
            futil.log(f'Error removing command from AssemblePanel: {str(e)}', adsk.core.LogLevels.WarningLogLevel)

        # Delete the command definition
        if command_definition:
            command_definition.deleteMe()
            futil.log(f'{CMD_NAME} command definition deleted')
            
    except Exception as e:
        futil.handle_error(f'Error in stop(): {str(e)}')
        futil.log(f'Error in stop: {str(e)}', adsk.core.LogLevels.ErrorLogLevel, True)


# Function that is called when a user clicks the corresponding button in the UI.
# This defines the contents of the command dialog and connects to the command related events.
def command_created(args: adsk.core.CommandCreatedEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Created Event')

    # Connect to the command events
    futil.add_handler(args.command.execute, command_execute, local_handlers=local_handlers)
    futil.add_handler(args.command.destroy, command_destroy, local_handlers=local_handlers)


# This event handler is called when the user clicks the OK button in the command dialog or 
# is immediately called after the created event not command inputs were created for the dialog.
def command_execute(args: adsk.core.CommandEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Execute Event')

    try:
        # Open a file dialog to select the STEP file
        file_dialog = ui.createFileDialog()
        file_dialog.isMultiSelectEnabled = False
        file_dialog.title = 'Select STEP File to Insert'
        file_dialog.filter = 'STEP files (*.step;*.stp);;All files (*.*)'
        
        # Show the dialog
        dialog_result = file_dialog.showOpen()
        
        if dialog_result == adsk.core.DialogResults.DialogOK:
            file_path = file_dialog.filename
            futil.log(f'Selected file: {file_path}')
            
            # Use the utility function to import the STEP file
            importMgr = app.importManager
            stpOptions = importMgr.createSTEPImportOptions(file_path)
            design = adsk.fusion.Design.cast(app.activeProduct)
            root = design.rootComponent
                
            # Keep track of components before import to identify the new one
            existing_count = root.occurrences.count
            importMgr.importToTarget(stpOptions, root)
            adsk.doEvents()

            # 3. Handle Move Command
            if root.occurrences.count > existing_count:
                new_component = root.occurrences.item(root.occurrences.count - 1)
                ui.activeSelections.clear()
                ui.activeSelections.add(new_component)

                ui.commandDefinitions.itemById('FusionMoveCommand').execute()
        
    except Exception as e:
        futil.handle_error(f'{CMD_NAME} Execute', show_message_box=True)


# This event handler is called when the command terminates.
def command_destroy(args: adsk.core.CommandEventArgs):
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Destroy Event')

    global local_handlers
    local_handlers = []

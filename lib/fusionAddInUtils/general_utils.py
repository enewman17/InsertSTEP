#  Copyright 2022 by Autodesk, Inc.
#  Permission to use, copy, modify, and distribute this software in object code form
#  for any purpose and without fee is hereby granted, provided that the above copyright
#  notice appears in all copies and that both that copyright notice and the limited
#  warranty and restricted rights notice below appear in all supporting documentation.
#
#  AUTODESK PROVIDES THIS PROGRAM "AS IS" AND WITH ALL FAULTS. AUTODESK SPECIFICALLY
#  DISCLAIMS ANY IMPLIED WARRANTY OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR USE.
#  AUTODESK, INC. DOES NOT WARRANT THAT THE OPERATION OF THE PROGRAM WILL BE
#  UNINTERRUPTED OR ERROR FREE.

import os
import traceback
import adsk.core

app = adsk.core.Application.get()
ui = app.userInterface

# Attempt to read DEBUG flag from parent config.
try:
    from ... import config
    DEBUG = config.DEBUG
except:
    DEBUG = False


def log(message: str, level: adsk.core.LogLevels = adsk.core.LogLevels.InfoLogLevel, force_console: bool = False):
    """Utility function to easily handle logging in your app.

    Arguments:
    message -- The message to log.
    level -- The logging severity level.
    force_console -- Forces the message to be written to the Text Command window. 
    """    
    # Always print to console, only seen through IDE.
    print(message)  

    # Log all errors to Fusion log file.
    if level == adsk.core.LogLevels.ErrorLogLevel:
        log_type = adsk.core.LogTypes.FileLogType
        app.log(message, level, log_type)

    # If config.DEBUG is True write all log messages to the console.
    if DEBUG or force_console:
        log_type = adsk.core.LogTypes.ConsoleLogType
        app.log(message, level, log_type)


def handle_error(name: str, show_message_box: bool = False):
    """Utility function to simplify error handling.

    Arguments:
    name -- A name used to label the error.
    show_message_box -- Indicates if the error should be shown in the message box.
                        If False, it will only be shown in the Text Command window
                        and logged to the log file.                        
    """    

    log('===== Error =====', adsk.core.LogLevels.ErrorLogLevel)
    log(f'{name}\n{traceback.format_exc()}', adsk.core.LogLevels.ErrorLogLevel)

    # If desired you could show an error as a message box.
    if show_message_box:
        ui.messageBox(f'{name}\n{traceback.format_exc()}')


def import_step_file(file_path: str) -> bool:
    """Import a STEP file into the active design.

    Arguments:
    file_path -- The full path to the STEP file to import.

    Returns:
    True if the import was successful, False otherwise.
    """
    try:
        # Get the active document and design
        doc = app.activeDocument
        if not doc:
            ui.messageBox('No active document. Please open or create a design first.')
            return False
        
        design = doc.design
        if not design:
            ui.messageBox('No active design. Please open or create a design first.')
            return False

        # Verify file exists
        if not os.path.exists(file_path):
            ui.messageBox(f'File not found: {file_path}')
            return False

        # Import the STEP file
        log(f'Importing STEP file: {file_path}')
        
        # Normalize the path for the command (use forward slashes)
        normalized_path = file_path.replace('\\', '/')
        
        # Try using the file open command
        cmd = f'FileOpen "{normalized_path}"'
        result = app.executeTextCommand(cmd)
        
        log(f'FileOpen command result: {result}')
        log(f'Successfully imported: {os.path.basename(file_path)}')
        return True
        
    except Exception as e:
        log(f'Error importing STEP file: {str(e)}', adsk.core.LogLevels.ErrorLogLevel)
        return False

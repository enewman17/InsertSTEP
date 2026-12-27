# Application Global Variables
# This module serves as a way to share variables across different
# modules (global variables).

import os

# Flag that indicates to run in Debug mode or not. When running in Debug mode
# more information is written to the Text Command window. Generally, it's useful
# to set this to True while developing an add-in and set it to False when you
# are ready to distribute it.
DEBUG = True

# Gets the name of the add-in from the name of the folder the py file is in.
# This is used when defining unique internal names for various UI elements 
# that need a unique name. It's also recommended to use a company name as 
# part of the ID to better ensure the ID is unique.
ADDIN_NAME = os.path.basename(os.path.dirname(__file__))

# Sanitize the ADDIN_NAME by removing spaces and special characters
# This is needed for command IDs which must be alphanumeric
ADDIN_NAME_SANITIZED = ADDIN_NAME.replace(' ', '_').replace('.', '_')

COMPANY_NAME = 'GonzoINC'  # Change this to your company name or a unique identifier

# Palettes
sample_palette_id = f'{COMPANY_NAME}_{ADDIN_NAME}_palette_id'

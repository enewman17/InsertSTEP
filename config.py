import os

# Set to True while developing to write all log messages to the Text Commands window.
DEBUG = False

# The command IDs are built from these names, so they must be unique to this add-in.
COMPANY_NAME = 'GonzoINC'
ADDIN_NAME = os.path.basename(os.path.dirname(__file__))
ADDIN_NAME_SANITIZED = ADDIN_NAME.replace(' ', '_').replace('.', '_')

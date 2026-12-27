"""Dialog for positioning a newly inserted component.

Used instead of Fusion's own Move command, which keeps its OK button disabled
until the component has been moved and cannot be controlled through the API.
Here OK is available immediately, so the component can be accepted where it is.
"""
import adsk.core
import adsk.fusion

from ...lib import fusionAddInUtils as futil
from ... import config

app = adsk.core.Application.get()
ui = app.userInterface

CMD_ID = f'{config.COMPANY_NAME}_{config.ADDIN_NAME_SANITIZED}_position'
CMD_NAME = 'Position STEP'
CMD_DESCRIPTION = 'Position the inserted component'
TRIAD_ID = 'triad'

# Keeps references to the event handlers so they are not garbage collected.
local_handlers = []

# The component being positioned, and where it and the triad started.
_occurrence: adsk.fusion.Occurrence = None
_start_transform: adsk.core.Matrix3D = None
_start_triad: adsk.core.Matrix3D = None


def start():
    # This command has no button. It is only launched by run().
    cmd_def = ui.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, CMD_DESCRIPTION)
    futil.add_handler(cmd_def.commandCreated, command_created)


def stop():
    cmd_def = ui.commandDefinitions.itemById(CMD_ID)
    if cmd_def:
        cmd_def.deleteMe()


def run(occurrence: adsk.fusion.Occurrence):
    """Open the dialog for the given occurrence, which must be directly under the root."""
    global _occurrence
    _occurrence = occurrence
    ui.commandDefinitions.itemById(CMD_ID).execute()


def command_created(args: adsk.core.CommandCreatedEventArgs):
    global _start_transform, _start_triad
    _start_transform = _occurrence.transform2
    _start_triad = triad_at_center(_occurrence)

    triad = args.command.commandInputs.addTriadCommandInput(TRIAD_ID, _start_triad)
    triad.hideAllScaling()
    triad.setFlipVisibility(False)
    triad.isVisible = True

    futil.add_handler(args.command.executePreview, command_preview, local_handlers=local_handlers)
    futil.add_handler(args.command.execute, command_execute, local_handlers=local_handlers)
    futil.add_handler(args.command.destroy, command_destroy, local_handlers=local_handlers)


def command_preview(args: adsk.core.CommandEventArgs):
    # Fusion undoes this before the next preview and before execute.
    triad = args.command.commandInputs.itemById(TRIAD_ID)
    if not triad.transform.isEqualTo(_start_triad):
        _occurrence.transform2 = moved_transform(triad.transform)


def command_execute(args: adsk.core.CommandEventArgs):
    try:
        triad = args.command.commandInputs.itemById(TRIAD_ID)
        if not triad.transform.isEqualTo(_start_triad):
            set_position(_occurrence, moved_transform(triad.transform))
    except Exception:
        futil.handle_error(CMD_NAME, show_message_box=True)


def command_destroy(args: adsk.core.CommandEventArgs):
    global _occurrence, _start_transform, _start_triad
    _occurrence = _start_transform = _start_triad = None
    local_handlers.clear()


def triad_at_center(occurrence: adsk.fusion.Occurrence) -> adsk.core.Matrix3D:
    """Returns an unrotated transform at the center of the component."""
    transform = adsk.core.Matrix3D.create()
    box = occurrence.boundingBox
    if box:
        low, high = box.minPoint, box.maxPoint
        transform.translation = adsk.core.Vector3D.create(
            (low.x + high.x) / 2, (low.y + high.y) / 2, (low.z + high.z) / 2)
    return transform


def moved_transform(triad_transform: adsk.core.Matrix3D) -> adsk.core.Matrix3D:
    """Returns the start transform with the triad's movement since the start applied to it."""
    to_triad_origin = _start_triad.copy()
    to_triad_origin.invert()

    transform = _start_transform.copy()
    transform.transformBy(to_triad_origin)
    transform.transformBy(triad_transform)
    return transform


def set_position(occurrence: adsk.fusion.Occurrence, transform: adsk.core.Matrix3D):
    # Editing the initial position avoids a "Capture Position" prompt later on,
    # but Fusion does not allow it in every case.
    try:
        occurrence.initialTransform = transform
    except RuntimeError:
        futil.log('Could not set the initial position; moving the component instead')
    difference = zip(occurrence.transform2.asArray(), transform.asArray())
    if any(abs(actual - wanted) > 1e-6 for actual, wanted in difference):
        occurrence.transform2 = transform

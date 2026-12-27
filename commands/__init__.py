from .InsertSTEP import entry as InsertSTEP

# Each command module must define start() and stop().
commands = [
    InsertSTEP
]


def start():
    for command in commands:
        command.start()


def stop():
    for command in commands:
        command.stop()

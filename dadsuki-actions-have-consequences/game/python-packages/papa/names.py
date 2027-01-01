"""The Playground button's random names, from mod/game/playground_names.txt."""


def read_names(text):
    """One name per line; blank lines and lines starting with # are skipped."""
    lines = (line.strip() for line in text.splitlines())
    return [line for line in lines if line and not line.startswith("#")]

"""Format a label with optional parent labels."""

import os


def label(name, parents=[]):
    return " / ".join([*parents, name])

"""Find the blocked prefixes that a command uses.

The hook script does the matching, so the report and the hook cannot disagree.
"""

import importlib.util
from pathlib import Path

HOOK_SCRIPT = Path(__file__).resolve().parents[2] / "conditions/pre_tool_use.py"


def _load_hook():
    spec = importlib.util.spec_from_file_location("pre_tool_use", HOOK_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_hook = _load_hook()


def hook_forms(prefix: list[str]) -> list[list[str]]:
    """Match literal and split selectors because shlex tokenizes unquoted +stable as two words."""
    forms = [prefix]
    if len(prefix) > 1 and prefix[0] == "cargo" and prefix[1].startswith("+"):
        forms.append(["cargo", "+", prefix[1][1:], *prefix[2:]])
    return forms


def blocked_forms(command: str, prefixes: list[list[str]]) -> set[str]:
    """Return every blocked prefix in the command, such as {"python -m pytest"}."""
    return {" ".join(prefix) for prefix in prefixes if _hook.is_blocked(command, hook_forms(prefix))}

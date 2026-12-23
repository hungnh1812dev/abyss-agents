"""Paths the agent tools use, read from the yaml block of AGENTS-SETUP.md at the repo root.

A missing file or key falls back to DEFAULTS. A key set to null turns its feature off: need(key) prints why and exits
with `code` (hooks use 0, so a session is never blocked). Paths are relative to the repo root, which the tools enter.
"""
import os
import sys

DEFAULTS = {
    "status_dir": ".agent-state",
    "docs_dir": "docs",
    "e2e_dir": "apps/e2e",
    "local_env": ".localEnv.agent",
    "code_graph": "graphify-out",
    "module_index": "docs/modules/MODULES.md",
    # session-gate limits (tokens); read by .claude/bin/session-gate. Same values as the hook's old constants.
    "session_context_limit": "150000",
    "session_min_growth": "20000",
    "session_checklist_limit": "40000",
    "session_break": "on",
}
ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SETUP_FILE = os.path.join(ROOT, "AGENTS-SETUP.md")


def _read_values():
    values = {}
    try:
        lines = open(SETUP_FILE, encoding="utf-8").read().splitlines()
    except FileNotFoundError:
        return values
    inside = False
    for line in lines:
        stripped = line.strip()
        if stripped == "```yaml":
            inside = True
            continue
        if inside and stripped == "```":
            break
        if inside and ":" in stripped and not stripped.startswith("#"):
            key, _, value = stripped.partition(":")
            value = value.strip().strip("\"'")
            values[key.strip()] = None if value in ("null", "~", "") else value
    return values


_VALUES = _read_values()


def path(key):
    if key not in DEFAULTS:
        raise KeyError(f"unknown setup key '{key}'")
    return _VALUES[key] if key in _VALUES else DEFAULTS[key]


def is_on(key):
    """False for null, off, false or no; an on/off key may be quoted or not."""
    return (path(key) or "off").lower() not in ("off", "false", "no")


def need(key, code=1):
    value = path(key)
    if value is None:
        sys.stderr.write(f"AGENTS-SETUP.md: {key} is null, so this feature is off.\n")
        sys.exit(code)
    return value

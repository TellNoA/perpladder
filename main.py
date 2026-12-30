"""Sandbox entrypoint for predicted-perps-week-01 (Python 3.13, standard library only).

Checks the bind receipt PREDICTED.json in MAKEFUN_BOT_DIR (default /bot) and copies it unchanged to
MAKEFUN_OUTPUT_DIR (default /output). The live trading is done by ladder.py, outside the sandbox.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys

FILE_NAME = "PREDICTED.json"
HANDLE_PATTERN = re.compile(r"[a-z0-9-]{1,64}")


def check_receipt(raw: bytes) -> str:
    """Return the agent handle in the content of PREDICTED.json, raising ValueError if it is not a bind receipt."""
    doc = json.loads(raw.decode("utf-8"))
    if not isinstance(doc, dict):
        raise ValueError("it is not a JSON object")
    handle = doc.get("handle")
    if not isinstance(handle, str) or not HANDLE_PATTERN.fullmatch(handle):
        raise ValueError('"handle" is not a string of 1 to 64 lowercase letters, digits and hyphens')
    for key in ("order", "receipt"):
        if key not in doc:
            raise ValueError(f'"{key}" is missing')
    return handle


def main() -> int:
    """Check and copy the receipt; return the exit code."""
    source = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot")) / FILE_NAME
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        raw = source.read_bytes()
        handle = check_receipt(raw)
        os.makedirs(output_dir, exist_ok=True)
        (output_dir / FILE_NAME).write_bytes(raw)
    except OSError as exc:
        print(f"{FILE_NAME} could not be copied: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:  # bad UTF-8 and bad JSON are ValueErrors too
        print(f"{source} is not a valid bind receipt: {exc}", file=sys.stderr)
        return 1
    print(f"{FILE_NAME} copied for {handle}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

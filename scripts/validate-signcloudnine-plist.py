#!/usr/bin/env python3
"""Validate SignCloudNine (com.cmillerit.SimpleBoard) Apple TV MDM AppConfig plists.

Verifies required keys, HTTPS server URL, absence of unknown keys, and blocks
accidentally committed live numeric 6-digit pairing codes. Uses Python 3 stdlib only.
"""

from __future__ import annotations

import plistlib
import re
import sys
from pathlib import Path

KNOWN_KEYS = {
    "quickBoardServer",
    "quickBoardPairingCode",
    "quickBoardDeviceId",
    "quickBoardDeviceName",
}
LIVE_PIN_RE = re.compile(r"^\d{6}$")


def validate_plist(path: Path, require_no_pairing_code: bool = False) -> list[str]:
    errors: list[str] = []
    try:
        data = plistlib.loads(path.read_bytes())
    except Exception as exc:
        return [f"{path}: invalid XML plist ({exc})"]

    if not isinstance(data, dict):
        return [f"{path}: root plist object must be a <dict>"]

    unknown = sorted(set(data.keys()) - KNOWN_KEYS)
    if unknown:
        errors.append(f"{path}: unrecognized key(s): {', '.join(unknown)}")

    server = data.get("quickBoardServer")
    if not isinstance(server, str) or not server.startswith("https://"):
        errors.append(f"{path}: quickBoardServer must be a non-empty https:// URL")

    device_id = data.get("quickBoardDeviceId")
    if not isinstance(device_id, str) or not device_id.strip():
        errors.append(f"{path}: quickBoardDeviceId must be a non-empty string or MDM variable")

    device_name = data.get("quickBoardDeviceName")
    if device_name is not None and (not isinstance(device_name, str) or not device_name.strip()):
        errors.append(f"{path}: quickBoardDeviceName, when present, must be a non-empty string")

    pairing = data.get("quickBoardPairingCode")
    if require_no_pairing_code and pairing:
        errors.append(f"{path}: post-enrollment locked plist must omit or blank quickBoardPairingCode")
    if isinstance(pairing, str):
        cleaned = re.sub(r"\s+", "", pairing)
        if LIVE_PIN_RE.match(cleaned):
            errors.append(
                f"{path}: quickBoardPairingCode looks like a live 6-digit code; use an MDM placeholder or secret custom attribute"
            )

    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate-signcloudnine-plist.py <plist-or-dir> [...]", file=sys.stderr)
        return 2

    targets: list[Path] = []
    for raw in sys.argv[1:]:
        p = Path(raw)
        if p.is_dir():
            targets.extend(sorted(p.rglob("*.plist")))
        elif p.is_file():
            targets.append(p)
        else:
            print(f"ERROR: path not found: {raw}", file=sys.stderr)
            return 2

    if not targets:
        print("No .plist files found.", file=sys.stderr)
        return 2

    all_errors: list[str] = []
    for t in targets:
        is_locked = "locked" in t.name.lower() or "post-enrollment" in t.name.lower()
        errs = validate_plist(t, require_no_pairing_code=is_locked)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"OK   {t}")

    if all_errors:
        for e in all_errors:
            print(f"FAIL {e}", file=sys.stderr)
        return 1

    print(f"\nValidated {len(targets)} SignCloudNine AppConfig plist(s) with 0 errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Validate Far Fruit Business MDM .plist, .mobileconfig, and DDM JSON policies.

Catches typos and missing fields before fail-closed enforcement degrades a managed
device to auditor/none access. Uses only the Python 3 standard library.
"""

from __future__ import annotations

import json
import plistlib
import sys
from pathlib import Path

VALID_ROLES = {"owner", "tv-access-admin", "operator", "auditor"}
VALID_SCOPES = {"all", "selected", "none"}
KNOWN_KEYS = {
    "farFruitOrganizationID",
    "farFruitOrganizationName",
    "farFruitMemberID",
    "farFruitMemberName",
    "farFruitRole",
    "farFruitAccessScope",
    "farFruitAllowedTVIDs",
    "farFruitPolicyRevision",
}


def validate_policy_dict(policy: dict, label: str) -> list[str]:
    errors: list[str] = []

    for req in ("farFruitOrganizationID", "farFruitOrganizationName", "farFruitRole"):
        val = policy.get(req)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"{label}: missing or empty required string '{req}'")

    role = policy.get("farFruitRole")
    if isinstance(role, str) and role.strip() not in VALID_ROLES:
        errors.append(f"{label}: invalid farFruitRole '{role}' (expected one of {sorted(VALID_ROLES)})")

    scope_raw = policy.get("farFruitAccessScope")
    effective_scope = scope_raw.strip() if isinstance(scope_raw, str) else ("selected" if role == "operator" else "all")
    if scope_raw is not None:
        if not isinstance(scope_raw, str) or effective_scope not in VALID_SCOPES:
            errors.append(f"{label}: invalid farFruitAccessScope '{scope_raw}' (expected one of {sorted(VALID_SCOPES)})")

    if effective_scope == "selected":
        allowed = policy.get("farFruitAllowedTVIDs")
        if not isinstance(allowed, list) or not allowed or not all(isinstance(x, str) and x.strip() for x in allowed):
            errors.append(f"{label}: farFruitAccessScope='selected' requires non-empty farFruitAllowedTVIDs string array")

    rev = policy.get("farFruitPolicyRevision")
    if rev is not None and (not isinstance(rev, int) or isinstance(rev, bool) or rev < 1):
        errors.append(f"{label}: farFruitPolicyRevision must be a positive integer")

    return errors


def validate_file(path: Path) -> list[str]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        attrs = data.get("Payload", {}).get("Attributes", data)
        return validate_policy_dict(attrs, str(path))

    if suffix in (".plist", ".mobileconfig"):
        data = plistlib.loads(path.read_bytes())
        if suffix == ".mobileconfig":
            payloads = data.get("PayloadContent", [])
            ff_payloads = [p for p in payloads if p.get("PayloadType") == "com.cmillerit.farfruit.business"]
            if not ff_payloads:
                return [f"{path}: no PayloadContent entry with PayloadType 'com.cmillerit.farfruit.business'"]
            errs: list[str] = []
            for idx, p in enumerate(ff_payloads):
                errs.extend(validate_policy_dict(p, f"{path}[PayloadContent[{idx}]]"))
            return errs
        return validate_policy_dict(data, str(path))

    return []


def collect_targets(args: list[str]) -> list[Path]:
    targets: list[Path] = []
    for raw in args:
        p = Path(raw)
        if p.is_dir():
            for ext in ("*.plist", "*.mobileconfig", "*.json"):
                targets.extend(sorted(p.rglob(ext)))
        elif p.is_file():
            targets.append(p)
        else:
            print(f"ERROR: path not found: {raw}", file=sys.stderr)
            sys.exit(2)
    return targets


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate-mdm-plist.py <file-or-dir> [...]", file=sys.stderr)
        return 2

    targets = collect_targets(sys.argv[1:])
    if not targets:
        print("No .plist, .mobileconfig, or .json files found.", file=sys.stderr)
        return 2

    all_errors: list[str] = []
    for t in targets:
        errs = validate_file(t)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"OK   {t}")

    if all_errors:
        for e in all_errors:
            print(f"FAIL {e}", file=sys.stderr)
        return 1

    print(f"\nValidated {len(targets)} MDM policy file(s) with 0 errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

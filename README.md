# Apple TV MDM Fleet Kit

Production-ready Apple MDM Managed App Configuration templates, macOS `.mobileconfig` profiles, iOS 18.4+ Declarative Device Management (`ManagedApp`) JSON payloads, cross-VLAN firewall rules, and a CI policy validator for deploying **Apple TV remote fleets** across K–12 schools, universities, corporate conference rooms, medical/dental clinics, hotels, and commercial AV installations.

Built for **[Far Fruit Business](https://farfruit.net/business)** (`com.cmillerit.farfruit.business` · **[App Store / ABM / ASM `id6847278274`](https://apps.apple.com/us/app/far-fruit-business/id6847278274)**) — a paid up-front Universal Volume Purchase (ABM / ASM) Apple TV remote for Mac, iPhone, and iPad with zero subscriptions, zero cloud telemetry, Direct-IP VLAN routing, and fail-closed RBAC.

> **Need a 1-page handout for Purchasing, Legal, or your CFO?** Download the **[Institutional Procurement & Security Brief (PDF)](far-fruit-business-procurement-brief.pdf)** (also hosted at `https://farfruit.net/far-fruit-business-procurement-brief.pdf`).
>
> **Prefer a visual builder?** Use the 100% client-side **[Fleet & MDM Configurator](https://farfruit.net/business/configure)** in your browser to build multi-team allowlists and download ready-to-upload `.plist`, `.mobileconfig`, DDM JSON, or full-fleet ZIP kits with zero server upload.

---

## Why IT Admins Use This Kit

1. **Replace $59 Siri Remotes at a fraction of the cost:** Physical Siri Remotes get lost, stolen, or die in classrooms and conference rooms. With Apple School Manager's 50% education volume discount (20+ licenses), Far Fruit Business costs **$14.99 one-time per controller** (**$29.99** via Apple Business Manager) with zero annual fees. Model your savings with the [School & Fleet ROI Calculator](https://farfruit.net/business/schools).
2. **Stop cross-room TV hijacking:** Pin each teacher's iPad, conference-room Mac, or clinic front-desk device to strictly its assigned Apple TV(s) using `farFruitRole = operator` + `farFruitAccessScope = selected`.
3. **Keep Apple TVs on isolated AV / IoT VLANs:** Apple's built-in Control Center remote relies on link-local Bonjour (`mDNS`) and breaks across subnets. Far Fruit connects by Direct IP (`TCP 49153` / `49152`) without fragile mDNS reflectors. See [firewall/cross-vlan-rules.md](firewall/cross-vlan-rules.md) and the [Cross-VLAN Guide](https://farfruit.net/guides/control-apple-tv-across-vlans).
4. **Pass FERPA, COPPA & HIPAA security reviews cleanly:** Zero user accounts, zero cloud command relay, zero analytics SDKs, and device-only Keychain pairing custody ([Business Privacy Policy](https://farfruit.net/business/privacy)).

---

## Repository Contents

| Path | Target Platform / MDM | Purpose |
| --- | --- | --- |
| [`templates/jamf-pro/classroom-operator.plist`](templates/jamf-pro/classroom-operator.plist) | Jamf Pro / Jamf School (iOS & iPadOS) | Lock a classroom teacher iPad to a single room's Apple TV |
| [`templates/mosyle/teacher-room-lock.plist`](templates/mosyle/teacher-room-lock.plist) | Mosyle Manager / Mosyle Fuse | Assign a grade-level or building operator scope |
| [`templates/kandji/conference-room-operator.plist`](templates/kandji/conference-room-operator.plist) | Kandji / Apple Business Essentials | Restrict executive/conference controllers to named room TVs |
| [`templates/intune/clinic-waiting-room.plist`](templates/intune/clinic-waiting-room.plist) | Microsoft Intune | Lock medical/dental front-desk iPads to waiting-room displays |
| [`templates/macos-mobileconfig/shared-mac-room-lock.mobileconfig`](templates/macos-mobileconfig/shared-mac-room-lock.mobileconfig) | macOS 14+ (MDM or unmanaged shared Mac) | Enforce `com.cmillerit.farfruit.business` managed preferences on Mac |
| [`templates/ddm-ios18/managed-app-config.json`](templates/ddm-ios18/managed-app-config.json) | iOS / iPadOS 18.4+ Declarative `ManagedApp` | Next-gen DDM payload for declarative MDM workflows |
| [`firewall/cross-vlan-rules.md`](firewall/cross-vlan-rules.md) | UniFi, pfSense, OPNsense, Tailscale, WireGuard | Minimal TCP port allowlist rules for routed Apple TV control |
| [`scripts/validate-mdm-plist.py`](scripts/validate-mdm-plist.py) | Local / CI validation (Python 3 stdlib) | Catch policy typos before fail-closed enforcement locks out devices |

---

## Managed App Configuration Schema (`com.cmillerit.farfruit.business`)

| Key | Type | Required (when managed) | Allowed Values / Notes |
| --- | --- | --- | --- |
| `farFruitOrganizationID` | String | Yes | Stable organization slug (e.g. `usd-420-westlake`) |
| `farFruitOrganizationName` | String | Yes | Organization display name shown in Settings → Organization |
| `farFruitMemberID` | String | Optional | Person, classroom, team, or device pool identifier |
| `farFruitMemberName` | String | Optional | Human-readable team or room assignment label |
| `farFruitRole` | String | Yes | `owner`, `tv-access-admin`, `operator`, or `auditor` |
| `farFruitAccessScope` | String | Optional | `all`, `selected`, or `none` (defaults to `selected` for `operator`, `all` otherwise) |
| `farFruitAllowedTVIDs` | Array\<String\> | When `selected` | Allowed Apple TV IDs (from in-app export or `manual:<ip>:49153`) |
| `farFruitPolicyRevision` | Integer | Optional | Monotonic policy revision number for IT audit clarity |

### Security Guarantees
- **Strict multi-source intersection:** If a device receives both legacy `com.apple.configuration.managed` and Declarative `ManagedApp` (or macOS managed preferences), the most restrictive role and the intersection of allowed TVs win.
- **Fail closed:** Any malformed managed payload, unknown `farFruitRole`, or unrecognized `farFruitAccessScope` degrades safely to `auditor` + `none` rather than widening access.
- **Device-only pairing custody:** Apple TV pairing private keys remain exclusively in each device's non-synchronizing Keychain and are never exported inside MDM files.

---

## Validate Templates Before Uploading to MDM

```bash
python3 scripts/validate-mdm-plist.py templates/jamf-pro/classroom-operator.plist
python3 scripts/validate-mdm-plist.py templates/
```

---

## Resources & Architecture

- **Far Fruit Business Overview:** https://farfruit.net/business
- **K–12 & Higher Ed (50% ASM Volume Discount + ROI Calculator):** https://farfruit.net/business/schools
- **Corporate Conference Rooms, Clinics & Commercial AV:** https://farfruit.net/business/conference-rooms
- **Free Client-Side Fleet & MDM Configurator:** https://farfruit.net/business/configure
- **Engineering Deep-Dive (Companion Link over Tailscale/VLANs & Sleep Sync):** https://farfruit.net/engineering/companion-link-tailscale-sleep-sync
- **Consumer Edition (Individual Mac, iPhone & iPad):** https://farfruit.net/

## License

MIT License — © 2026 Charles Miller IT Consulting, LLC.

# SignCloudNine Apple TV MDM Deployment Runbook (`com.cmillerit.SimpleBoard`)

Deploy native tvOS digital signage to supervised Apple TVs enrolled via Apple Business Manager (ABM) or Apple School Manager (ASM) using **two separate MDM groups** so Single App Mode never blocks app installation or updates.

- **App Store (tvOS):** https://apps.apple.com/us/app/signcloudnine-signage/id6447579801
- **Bundle Identifier:** `com.cmillerit.SimpleBoard`
- **Full Official Runbook:** https://signcloudnine.com/mdm-setup
- **Product Specifications & Limits:** https://signcloudnine.com/specifications

## Mandatory Deployment Sequence

**Install -> Configure -> Launch -> Verify `Playing` -> Remove pairing credential -> Apply Single App Mode**

1. **Create a unique 24-hour setup code per Apple TV** in SignCloudNine (`Screens -> Add screen`, or via the authenticated batch handoff for larger fleets). Never reuse one setup code across multiple Apple TVs.
2. **Assign the tvOS app (`com.cmillerit.SimpleBoard`)** to **Group A (`Install & Enroll`)** and confirm MDM reports the app installed.
3. **Push Managed App Configuration** using [`simplemdm-appconfig.plist`](simplemdm-appconfig.plist) (SimpleMDM) or [`jamf-appconfig.plist`](jamf-appconfig.plist) (Jamf Pro / Jamf School). Never store workspace passwords, admin tokens, or bearer secrets in MDM.
4. **Launch SignCloudNine once** (via MDM or locally) while the Apple TV is online so the app claims its one-time code and downloads its assigned board revision.
5. **Confirm `Playing` and the expected revision** inside SignCloudNine's `Screens` view and visually on the physical HDMI display. "App installed" in MDM does not prove board playback.
6. **Remove `quickBoardPairingCode`** by switching to [`post-enrollment-locked.plist`](post-enrollment-locked.plist) (or clearing the `scn_pairing_code` custom attribute), move the Apple TV into **Group B (`Signage Lock`)**, and apply **Single App Lock** targeting `com.cmillerit.SimpleBoard`.

## Updating the App Later

Temporarily move the Apple TV from **Group B (`Signage Lock`)** back to **Group A (`Install & Enroll`)** so tvOS can install the update, confirm `Playing` again, then return the device to **Group B**.

## MDM Workflow Verification Status

| MDM Platform | Template | Status |
|---|---|---|
| SimpleMDM (`{{scn_*}}` custom attributes) | `signage/simplemdm-appconfig.plist` | Documented primary workflow |
| Jamf Pro / Jamf School (`$SERIALNUMBER` / `$DEVICENAME`) | `signage/jamf-appconfig.plist` | Standard Apple Managed App Config schema — operator-verify in Jamf staging before fleet rollout |
| Apple TV Remote Troubleshooting (VLAN / Tailscale) | `../firewall/cross-vlan-rules.md` | Use [Far Fruit Business](https://farfruit.net/business) for authorized Direct-IP control on segmented subnets; does not bypass tvOS Single App Mode |

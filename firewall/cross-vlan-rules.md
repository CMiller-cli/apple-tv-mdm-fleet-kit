# Cross-VLAN & Private VPN Firewall Rules for Apple TV Companion Link

When Apple TVs live on an isolated **AV / IoT VLAN** (recommended in schools, clinics, offices, and homelabs so guests/students cannot broadcast-hijack displays), Apple's built-in Control Center Remote stops working because Bonjour (`mDNS` UDP 5353) does not cross Layer 3 routers without fragile reflectors.

**Far Fruit** and **Far Fruit Business** connect directly by IP address or internal DNS hostname over TCP—no mDNS reflection or cloud relay required.

## Minimal Required Firewall Rules

| Direction | Source | Destination | Protocol / Port | Notes |
| --- | --- | --- | --- | --- |
| Allow (New + Established) | Authorized controller VLAN / Staff subnet / Tailscale tailnet | Apple TV AV/IoT VLAN (static DHCP leases) | **TCP `49152–49153`** | Companion Link transport (`49153` tried first on modern tvOS with fast failover to `49152`) |
| Allow (Established/Related) | Apple TV AV/IoT VLAN | Authorized controller VLAN | **TCP (return traffic)** | Stateful return path; do **not** allow new inbound connections from AV VLAN to staff/corporate LAN |
| Deny (Default) | Student / Guest Wi-Fi VLAN | Apple TV AV/IoT VLAN | All | Prevents students/guests from discovering or interrupting Apple TVs |

> **Security rule:** Never expose TCP `49152–49153` to the public internet. Only allow routed access over private internal VLANs or authenticated private VPNs (Tailscale, WireGuard, site-to-site IPsec).

## UniFi Network Checklist

1. Assign **Fixed IP** reservations to each classroom/conference-room Apple TV on your AV/IoT VLAN (e.g. `10.40.20.201`–`10.40.20.250`).
2. Create a **Port Group**: `AppleTV_Companion_Link` containing TCP ports `49152`, `49153`.
3. Create a **LAN In** (or Zone-Based) Allow rule:
   - **Source:** Staff / Teacher / AV Controller VLAN (or specific controller IP group)
   - **Destination:** Apple TV AV VLAN + Port Group `AppleTV_Companion_Link`
   - **Match State:** New, Established, Related
4. Keep **mDNS / Multicast DNS** reflection **OFF** between Student/Guest VLANs and the AV VLAN.
5. Add each room's `manual:<apple-tv-ip>:49153` identifier into your MDM allowlist via the **[Far Fruit Fleet & MDM Configurator](https://farfruit.net/business/configure)**.

## Related Walkthroughs

- [Control Apple TV Across Segmented VLANs](https://farfruit.net/guides/control-apple-tv-across-vlans)
- [Control Apple TV Over Tailscale & MagicDNS](https://farfruit.net/guides/control-apple-tv-over-tailscale)
- [Control Apple TV Over WireGuard](https://farfruit.net/guides/control-apple-tv-over-wireguard)
- [Engineering Deep-Dive: Pure-Swift Companion Link & Sleep Sync](https://farfruit.net/engineering/companion-link-tailscale-sleep-sync)

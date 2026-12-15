# Reproducible Apple TV Signage Offline & Layout-Lock Benchmark

Companion repository fixture for **[signcloudnine.com/apple-tv-offline-playback-test](https://signcloudnine.com/apple-tv-offline-playback-test)**.

> **Integrity Notice:** This repository publishes the reproducible test protocol and empty recording schema (`results-template.csv`). Do not submit simulated or dashboard-only results; every populated row must reflect a physical Apple TV observed on a real HDMI display.

## Required Apparatus

- Physical Apple TV 4K (log exact model identifier and tvOS version)
- HDMI television + external camera or phone recording the television alongside a wall-clock timer
- Released tvOS build of [SignCloudNine: Signage (`id6447579801`)](https://apps.apple.com/us/app/signcloudnine-signage/id6447579801)
- Wired Ethernet cable (or switch port / VLAN toggle) for clean, repeatable disconnect & reconnect events

## Six Experiments

1. **Disconnect after full cache:** Verify `Playing` on a multi-zone board (PNG + MP4). Unplug Ethernet for 15 minutes. Log any blank frames, error banners, or stalls seen on the television.
2. **Interrupt mid-update download:** Publish a 25–45 MB replacement MP4 to one zone. Unplug Ethernet 2–4 seconds after download starts. Confirm last-known-good revision stays playing with zero black frames.
3. **Cross scheduled shift offline:** Cache two boards behind a recurring schedule rule, disconnect Ethernet 5 minutes before switchover, and record exact on-screen behavior across the boundary.
4. **Cold reboot while disconnected:** Power-cycle the Apple TV while disconnected (test standalone and under MDM Single App Lock). Log exact seconds to cached playback or document any cold-boot requirement.
5. **Reconnect & revision convergence:** Plug Ethernet back in after Experiment 02 and time how many seconds elapse until the replacement revision displays on TV and reports `Confirmed` in the manager (repeat 3×).
6. **10× zone media replacement:** Replace an asset inside one zone 10 consecutive times and verify zero delta in protected zone geometry (`w, h, x, y, r, z, o`) and zone IDs.

## Recording Results

Copy `results-template.csv` to `results-<date>-<tester>.csv`, fill every column truthfully (including failures or caveats), and publish or open a PR so other Apple IT administrators can compare real-world hardware outcomes.

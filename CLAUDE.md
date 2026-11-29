# Project context for Claude Code

## Goal
Replace the official My Peugeot Android app for my own car. The app gets
vehicle data from the car over **Bluetooth Low Energy (BLE)**. We are mapping
that BLE link so a script or Home Assistant can read the same data.

Scope: my own car, my own account, personal interoperability use.

## Where this runs
This session runs on my Mac, near the car. Use macOS tools:
- Python `bleak` (CoreBluetooth). Device IDs are CoreBluetooth UUIDs, not MACs.
- `adb` (Homebrew `android-platform-tools`) to pull the phone's HCI snoop log.
- Wireshark to read `btsnoop_hci.log` (filter: `btatt`).
- `jadx` / `apktool` for the APK.
If Bluetooth returns nothing, Terminal probably lacks Bluetooth permission:
System Settings → Privacy & Security → Bluetooth.

## Hard rules
- **Read-only.** Never write to a GATT characteristic unless I explicitly ask
  in that turn and we have decided what the write does.
- Do not bypass, brute-force or clone the digital-key/pairing authentication.
- Never commit captures, device IDs, MAC addresses, VIN, keys, tokens or the APK.
  Raw output goes in `captures/` (git-ignored). Commit only decoded findings.
- Ask before pushing.

## Files
- `src/scan.py`: read-only BLE scanner (`--seconds`, `--connect ID`, `--read`).
- `docs/ble.md`: services, characteristics, action log, open questions. Main notebook.
- `docs/api.md`: cloud endpoints (secondary; remote features only).
- `scripts/setup_mac.sh`: one-time setup.

## Current status
- Plan and scaffolding done. `src/scan.py` compiles but has never been run against a device.
- Nothing about the car's BLE is known yet.

## Next steps
1. Run `scripts/setup_mac.sh` if `.venv` is missing.
2. Scan: `python3 src/scan.py --seconds 30 | tee captures/scan_$(date +%s).txt`.
   Identify the car: strongest RSSI, PSA/Peugeot name, manufacturer data.
   Compare with a scan away from the car if unsure.
3. Enumerate GATT with `--connect ID`, then `--read`. Record UUIDs and
   properties in `docs/ble.md`. Note auth/encryption failures.
4. HCI snoop log from the phone while using the app, one action at a time.
   Match ATT writes/notifications to actions in the `docs/ble.md` action log.
5. Decode payloads. Then build a read-only client and a Home Assistant hook.

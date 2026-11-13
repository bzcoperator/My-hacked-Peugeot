# My Hacked Peugeot

Goal: stop depending on the official My Peugeot Android app. Understand the
app's traffic and auth flow well enough to talk to the car's connected-car API
directly, from a script or a Home Assistant integration.

Scope: my own vehicle, my own account, personal use. Interoperability work only.

## Approach (BLE-first)

The app receives vehicle data over Bluetooth, so the primary path is the
local BLE link. The cloud/OAuth work is secondary and only matters for
remote features.

1. **Capture the BLE traffic**
   - Enable *Bluetooth HCI snoop log* on the Android phone (Developer options),
     then use the app near the car. Pull `btsnoop_hci.log` with `adb bugreport`
     or from the device path. Keep captures out of git.
   - Optional: an nRF52840 dongle with Nordic's BLE sniffer for over-the-air
     capture without the phone.
2. **Map the GATT database**
   - Scan with nRF Connect or `bleak` to list services, characteristics and
     descriptors. Record UUIDs and properties (read/write/notify) in
     `docs/ble.md`.
   - Subscribe to notify characteristics while doing one action at a time
     (open a door, refresh status, climate on) and log which values change.
3. **Decode the payloads**
   - Compare captures across actions and states (doors open/closed, charge
     level, mileage) to infer byte layouts and scaling.
   - Check whether values are encrypted or signed at the application layer,
     beyond BLE link encryption. This decides how hard the protocol is.
4. **Check the app's code**
   - Use jadx on the APK to locate the BLE UUIDs, parsers and any crypto
     routines, which speeds up step 3.
5. **Build a read-only BLE client** (`src/`) using `bleak` on a Raspberry Pi
   or other host near the car. Expose status to Home Assistant. Add write
   commands only after read is stable and the pairing/auth model is understood.
6. **Cloud API (secondary)**: only for remote features (location, remote
   start). Use `docs/api.md` and the existing projects linked below.

## Safety rules

- Read-only first. Write or command characteristics (unlock, climate, engine)
  get confirmation logic and rate limits before they are exposed.
- Do not bypass or clone the digital-key authentication. Work only on data
  and commands your own app session is already allowed to use.
- Never commit captures, keys, pairing data, VINs or MAC addresses.

## Known landscape (as of 2026-11)

- `flobz/psa_car_controller`: Docker controller for PSA cars on the
  connected_car v4 API. Its docs say the official API spec is incomplete and
  partly wrong. Users report OTP/SMS and `invalid_grant` token issues.
- Home Assistant community integration for Stellantis vehicles
  (andreadegiovine) and the REST-sensor guide by Flodu31.
- Check these first: their issue trackers will show which endpoints still work
  and what Stellantis changed recently. Do not reinvent the login flow if an
  existing client already handles it.

## Legal note

In the EU, decompilation for interoperability is permitted by the Software
Directive (2009/24/EC, art. 6) under its conditions. Using an app to access
your own car's data is covered by the Data Act on connected products. Do not
publish the app's proprietary code or client secrets.

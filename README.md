# My Hacked Peugeot

Goal: stop depending on the official My Peugeot Android app. Understand the
app's traffic and auth flow well enough to talk to the car's connected-car API
directly, from a script or a Home Assistant integration.

Scope: my own vehicle, my own account, personal use. Interoperability work only.

## Approach

1. **Get the APK** you installed (`adb shell pm path <pkg>` then `adb pull`),
   or from a mirror you already trust. Keep it out of git (see `.gitignore`).
2. **Static analysis** with jadx / apktool:
   - find the base URLs, client ID/secret and OAuth flow
   - find the vehicle command/status endpoints and their payloads
   - check for certificate pinning (`network_security_config.xml`, OkHttp
     `CertificatePinner`)
3. **Dynamic analysis** on a phone or emulator you control:
   - proxy traffic through mitmproxy/Burp with the app's CA installed
   - if pinned, bypass with Frida (`objection android sslpinning disable`)
     or patch the APK
   - record one action at a time (status refresh, preconditioning, doors) and
     diff the requests
4. **Document** every endpoint in `docs/api.md`: method, path, headers (names
   only, never values), request/response schema, observed errors.
5. **Build a client** (`src/`) that performs login, refresh tokens and reads
   vehicle status. Start read-only. Add remote commands only after the read
   path is stable.
6. **Integrate** with Home Assistant (REST/custom component) or run as a CLI.

## Safety rules

- Read-only first. Remote commands (unlock, climate, horn, engine) get
  confirmation logic and rate limits before they are exposed.
- Never commit credentials, tokens, VINs, or captured traffic.
- Keep secrets in environment variables or a local secrets file in `.gitignore`.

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

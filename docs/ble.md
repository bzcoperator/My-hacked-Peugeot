# BLE notes

Record only UUIDs, properties and decoded meanings. Do not record MAC
addresses, pairing keys, bonding data or VIN.

## Services

| Service UUID | Name / guess | Notes |
|---|---|---|

## Characteristics

| Char UUID | Service | Properties (R/W/N/I) | Meaning | Confirmed by |
|---|---|---|---|---|

## Action log

Capture one action per row: time, action, characteristics written or notified.

| Date | Action | Characteristics touched | Result |
|---|---|---|---|

## Open questions

- Is application-layer encryption or signing used on top of BLE link encryption?
- What triggers pairing and bonding, and does the phone key sit in the app or the OS?

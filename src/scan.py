"""Read-only BLE scanner for the car. Never writes to any characteristic.

Usage:
  python3 src/scan.py                      # list nearby devices for 15 s
  python3 src/scan.py --seconds 30         # longer scan
  python3 src/scan.py --connect <id>       # list GATT services/characteristics
  python3 src/scan.py --connect <id> --read  # also read readable values

On macOS, <id> is a CoreBluetooth UUID (not a MAC address).
Output may contain identifiers: keep it out of git (captures/ is ignored).
"""
import argparse
import asyncio

from bleak import BleakClient, BleakScanner


async def scan(seconds: float) -> None:
    found = await BleakScanner.discover(timeout=seconds, return_adv=True)
    rows = sorted(found.values(), key=lambda da: da[1].rssi, reverse=True)
    for dev, adv in rows:
        name = adv.local_name or dev.name or "-"
        mfr = {f"0x{k:04x}": v.hex() for k, v in adv.manufacturer_data.items()}
        print(f"{adv.rssi:>4} dBm  {dev.address}  {name}")
        if adv.service_uuids:
            print(f"           services: {', '.join(adv.service_uuids)}")
        if mfr:
            print(f"           manufacturer: {mfr}")


async def inspect(address: str, read: bool) -> None:
    async with BleakClient(address, timeout=20) as client:
        print(f"connected: {client.is_connected}")
        for svc in client.services:
            print(f"\n[service] {svc.uuid}  {svc.description}")
            for ch in svc.characteristics:
                props = ",".join(ch.properties)
                line = f"  [char] {ch.uuid}  ({props})  {ch.description}"
                if read and "read" in ch.properties:
                    try:
                        val = await client.read_gatt_char(ch)
                        line += f"\n         value: {val.hex()}"
                    except Exception as exc:  # auth/encryption errors are informative
                        line += f"\n         read failed: {exc}"
                print(line)
                for desc in ch.descriptors:
                    print(f"    [desc] {desc.uuid}  {desc.description}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=15)
    ap.add_argument("--connect", metavar="ID")
    ap.add_argument("--read", action="store_true")
    args = ap.parse_args()
    if args.connect:
        asyncio.run(inspect(args.connect, args.read))
    else:
        asyncio.run(scan(args.seconds))


if __name__ == "__main__":
    main()

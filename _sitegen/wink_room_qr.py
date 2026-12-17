#!/usr/bin/env python3
"""Make a Wink One room QR code for one event.

Usage (from the _sitegen folder):
    pip3 install qrcode
    python3 wink_room_qr.py <venue-id> "<Event name>" <hours-open>
Example:
    python3 wink_room_qr.py detroit-expo-jan "Detroit Small Business Expo" 10

It prints:
  1. the room link that goes in the QR code
  2. the SQL line to paste into Supabase (SQL Editor) so the room exists
It saves the QR code as SVG and PNG in _sitegen/venue-qr/ (not committed, not on the website),
because the QR holds the room key. Print it and post it at the event only.
"""
import os, re, secrets, sys

import qrcode
import qrcode.image.svg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "venue-qr")
BASE = "https://praterapps.com/winkone/room/"


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    venue, name, hours = sys.argv[1].lower(), sys.argv[2].strip(), sys.argv[3]
    if not re.fullmatch(r"[a-z0-9-]{2,40}", venue):
        sys.exit("venue-id: 2-40 characters, only a-z, 0-9 and -")
    if not name:
        sys.exit("Event name is empty")
    if not hours.isdigit() or not 1 <= int(hours) <= 336:
        sys.exit("hours-open: a whole number from 1 to 336")

    key = secrets.token_urlsafe(18)
    url = f"{BASE}?v={venue}&k={key}"
    os.makedirs(OUT, exist_ok=True)

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=20)
    qr.add_data(url)
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(os.path.join(OUT, f"{venue}.png"))
    qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage).save(os.path.join(OUT, f"{venue}.svg"))

    sql_name = name.replace("'", "''")
    print("Room link (in the QR code):")
    print(" ", url)
    print("\nPaste into Supabase SQL Editor and Run:")
    print(f"  insert into public.wink_venues (id, name, room_key, opens_at, closes_at) values "
          f"('{venue}', '{sql_name}', '{key}', now(), now() + interval '{int(hours)} hours');")
    print(f"\nQR saved: {OUT}/{venue}.png and .svg")


if __name__ == "__main__":
    main()

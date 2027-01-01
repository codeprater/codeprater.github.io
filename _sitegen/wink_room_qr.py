#!/usr/bin/env python3
"""Make the QR codes for one Wink One event.

Usage (from the _sitegen folder):
    pip3 install qrcode pillow
    python3 wink_room_qr.py <event-id> "<Event name>" <hours-open>
Example:
    python3 wink_room_qr.py eastern-market-jan "Eastern Market" 10

It saves two QR codes in _sitegen/venue-qr/ (not committed, not on the website):
  <event-id>-SHOPPERS.png  for the sign everyone scans
  <event-id>-VENDORS.png   give this only to vendors: it lets them put up a card
It prints the line to paste into Supabase (SQL Editor) so the event exists.
"""
import os, re, secrets, sys

import qrcode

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

    shopper, vendor = secrets.token_urlsafe(18), secrets.token_urlsafe(18)
    links = {"SHOPPERS": f"{BASE}?v={venue}&k={shopper}", "VENDORS": f"{BASE}join/#v={venue}&k={vendor}"}
    os.makedirs(OUT, exist_ok=True)
    for who, url in links.items():
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=20)
        qr.add_data(url)
        qr.make(fit=True)
        path = os.path.join(OUT, f"{venue}-{who}.png")
        qr.make_image(fill_color="black", back_color="white").save(path)
        print(f"{who}: {url}\n  saved {path}")

    sql_name = name.replace("'", "''")
    print("\nPaste into Supabase SQL Editor and Run. The event opens now:")
    print(f"  insert into public.wink_venues (id, name, room_key, vendor_key, opens_at, closes_at) values "
          f"('{venue}', '{sql_name}', '{shopper}', '{vendor}', now(), now() + interval '{int(hours)} hours');")


if __name__ == "__main__":
    main()

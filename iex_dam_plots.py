#!/usr/bin/env python3
"""
Download IEX Day-Ahead Market aggregate demand-supply (buy/sell curve) plots
for every 15-minute block in a date range.

Usage:
    pip install requests
    python iex_dam_plots.py                                  # 01-01-2026 .. 30-01-2026
    python iex_dam_plots.py --start 01-01-2026 --end 30-01-2026 --out iex_plots
    python iex_dam_plots.py --start 05-01-2026 --end 05-01-2026 --blocks 00:00 12:00

Dates are DD-MM-YYYY (as on the IEX site). Files are saved as
    <out>/<YYYY-MM-DD>/BuySellCurve<YYYYMMDD>_<HHMM>-<HHMM>.<ext>
Files that already exist are skipped, so you can re-run after an interruption.
"""
import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from urllib.parse import quote

import requests

# The IEX page shows each plot through its public Next.js image proxy, which
# fetches the file from IEX's internal image server.
PROXY = "https://www.iexindia.com/_next/image?url={url}&w=1920&q=75"
SOURCE = ("http://192.168.24.62:3000/images/DAM/{y}/{mon}/{d}/"
          "BuySellCurve{ymd}_{start}-{end}.jpeg")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"),
    "Referer": "https://www.iexindia.com/market-data/day-ahead-market/aggregate-demand-supply",
    "Accept": "image/jpeg,image/png,image/*;q=0.8",
}
EXT = {"image/jpeg": "jpeg", "image/png": "png", "image/webp": "webp"}


def blocks():
    """All 96 blocks of a day as ('0000','0015') ... ('2345','2400')."""
    for i in range(96):
        s, e = i * 15, (i + 1) * 15
        yield f"{s // 60:02d}{s % 60:02d}", f"{e // 60:02d}{e % 60:02d}"


def build_url(day, start, end):
    src = SOURCE.format(y=day.year, mon=MONTHS[day.month - 1], d=day.day,
                        ymd=day.strftime("%Y%m%d"), start=start, end=end)
    return PROXY.format(url=quote(src, safe=""))


def download(session, day, start, end, out_dir, retries=3):
    folder = os.path.join(out_dir, day.strftime("%Y-%m-%d"))
    base = f"BuySellCurve{day:%Y%m%d}_{start}-{end}"
    for ext in EXT.values():
        if os.path.exists(os.path.join(folder, f"{base}.{ext}")):
            return "skip", base
    url = build_url(day, start, end)
    for attempt in range(1, retries + 1):
        try:
            r = session.get(url, headers=HEADERS, timeout=30)
            ctype = r.headers.get("content-type", "").split(";")[0]
            if r.status_code == 200 and ctype.startswith("image/"):
                os.makedirs(folder, exist_ok=True)
                path = os.path.join(folder, f"{base}.{EXT.get(ctype, 'img')}")
                with open(path, "wb") as f:
                    f.write(r.content)
                return "ok", base
            if r.status_code in (400, 404):
                return f"missing ({r.status_code})", base
        except requests.RequestException as exc:
            err = exc
        time.sleep(2 * attempt)
    return "failed", base


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", default="01-01-2026", help="first date, DD-MM-YYYY")
    p.add_argument("--end", default="30-01-2026", help="last date, DD-MM-YYYY (inclusive)")
    p.add_argument("--out", default="iex_dam_plots", help="output folder")
    p.add_argument("--blocks", nargs="*", metavar="HH:MM",
                   help="only these block start times, e.g. 00:00 06:00 (default: all 96)")
    p.add_argument("--workers", type=int, default=4, help="parallel downloads (keep it small)")
    a = p.parse_args()

    d0 = datetime.strptime(a.start, "%d-%m-%Y").date()
    d1 = datetime.strptime(a.end, "%d-%m-%Y").date()
    if d1 < d0:
        sys.exit("--end is before --start")
    wanted = {b.replace(":", "") for b in a.blocks} if a.blocks else None

    jobs = []
    day = d0
    while day <= d1:
        for s, e in blocks():
            if wanted is None or s in wanted:
                jobs.append((day, s, e))
        day += timedelta(days=1)
    print(f"{len(jobs)} plots from {d0} to {d1} -> {os.path.abspath(a.out)}")

    counts = {}
    with requests.Session() as session, ThreadPoolExecutor(a.workers) as pool:
        futures = [pool.submit(download, session, d, s, e, a.out) for d, s, e in jobs]
        for n, fut in enumerate(as_completed(futures), 1):
            status, name = fut.result()
            counts[status] = counts.get(status, 0) + 1
            if status not in ("ok", "skip"):
                print(f"  {name}: {status}")
            if n % 50 == 0 or n == len(jobs):
                print(f"  {n}/{len(jobs)} done")
    print("Summary:", ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()

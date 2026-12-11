import argparse
import random
import threading
import time

import httpx

parser = argparse.ArgumentParser()
parser.add_argument("--target", required=True, help="e.g. http://localhost/events/")
parser.add_argument("--rate", type=int, default=50, help="requests per second")
parser.add_argument("--inject-errors", action="store_true")
parser.add_argument("--error-ratio", type=float, default=0.3)
args = parser.parse_args()

error_url = args.target.rstrip("/") + "/simulate-error"
stats = {"ok": 0, "err": 0}
lock = threading.Lock()


def fire():
    url = args.target
    if args.inject_errors and random.random() < args.error_ratio:
        url = error_url
    try:
        r = httpx.get(url, timeout=5)
        key = "err" if r.status_code >= 500 else "ok"
    except Exception:
        key = "err"
    with lock:
        stats[key] += 1


print(f"Sending {args.rate} req/s to {args.target} (Ctrl+C to stop)")
try:
    while True:
        start = time.time()
        for _ in range(args.rate):
            threading.Thread(target=fire, daemon=True).start()
        with lock:
            print(f"ok={stats['ok']} errors={stats['err']}", end="\r")
        time.sleep(max(0, 1 - (time.time() - start)))
except KeyboardInterrupt:
    print(f"\nStopped. ok={stats['ok']} errors={stats['err']}")
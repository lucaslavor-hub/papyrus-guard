"""Download just the public CT blocks listed in ct.sha256 to a new local cache."""

from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib, time

root = Path("example-ct")
base = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc0009B/volumes/20250521125136-8.640um-1.2m-116keV-masked.zarr/0/"


def fetch(line):
    digest, key = line.split()
    p = root / key
    if p.exists():
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected file {p}")
        return
    for i in range(4):
        try:
            with urlopen(base + key, timeout=60) as r:
                data = r.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected data {key}")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            break
        except OSError:
            if i == 3:
                raise
            time.sleep(2**i)


with ThreadPoolExecutor(5) as pool:
    list(
        pool.map(fetch, Path(__file__).with_name("ct.sha256").read_text().splitlines())
    )

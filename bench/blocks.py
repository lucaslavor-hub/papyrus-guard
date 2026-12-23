"""Fetch the registered CT subset used for 84 complete pairs. Run from project root."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import hashlib, json

urls = {}
for prefix in ("assay", "holdout"):
    urls.update(json.loads(Path(prefix, "urls.json").read_text()))
root = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"


def get(line):
    digest, path = line.split()
    p = Path(path)
    if (
        len(p.parts) != 4
        or p.parts[0] != "inputs"
        or p.parts[2] != "blocks"
        or not all(c.isdigit() for c in p.name.split("_"))
    ):
        raise ValueError(path)
    url = root + urls[p.parts[1]]["vol"] + "0/" + p.name.replace("_", "/")
    data = p.read_bytes() if p.exists() else urlopen(url, timeout=45).read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


with ThreadPoolExecutor(4) as pool:
    list(pool.map(get, Path("bench/blocks.sha256").read_text().splitlines()))

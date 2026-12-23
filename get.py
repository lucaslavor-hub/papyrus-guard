import json, subprocess
from pathlib import Path

for part in ["assay", "holdout"]:
    for key, d in json.load(open(part + "/urls.json")).items():
        path = Path("inputs") / key
        path.mkdir(exist_ok=True, parents=True)
        for f in ["x.tif", "y.tif", "z.tif", "meta.json"]:
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"
                    + d["mesh"]
                    + f,
                    "-o",
                    str(path / f),
                ],
                check=True,
            )
path = Path("w058")
path.mkdir(exist_ok=True)
for f in ["x.tif", "y.tif", "z.tif", "meta.json"]:
    subprocess.run(
        [
            "curl",
            "-fsSL",
            "--retry",
            "3",
            "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc1447/segments/20260928183143-w058/mesh/20260928183143-on-20250521151220-8.64um.tifxyz/"
            + f,
            "-o",
            str(path / f),
        ],
        check=True,
    )

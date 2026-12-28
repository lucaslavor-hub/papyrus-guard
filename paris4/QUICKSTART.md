# Review PHercParis4 in Villa workflows

[English technical report](Paris4-Study.pdf) · [Offline reviewer](Paris4-Review.html) · [Source and benchmark](README.md)

Download the raw HTML and open the saved file locally. It embeds 18 review examples, registered predictions, CT controls and classifier results. Select an example and switch the threshold on and off. No data download, network access or Python installation is required to inspect the file.

## Generate a TIFXYZ review copy

Use Linux, Python 3.12 and about 6 GB of available RAM. Run from paris4/ in a clean checkout. For a first run without the archived inputs, execute the following.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash fetch.sh
python villa_review.py 20260623143441 review --july 20260701183126
```

For local data, skip fetch.sh and pass the actual TIFXYZ directory paths directly. Each archive must contain exactly the original meta.json and x, y, z TIFFs. The program checks all hashes and refuses an existing destination. The temporary workspace uses symlinks. No Git checkout of Villa or changes to its source are needed.

- Omit --july to reproduce the selective 39,406-run output. With July, expect 17,591 runs and 140,728 vertices.
- Supply --exclude protected.tif for an aligned binary exclusion mask. Protected training samples cause an explicit refusal. No VC3D exclusions are loaded automatically.
- Inspect review/changes.tif, rows.csv and optional verification.csv. Use review/proposal.tifxyz as a separate candidate surface. Keep it outside the source volume package until reviewed against the original CT. This CLI does not install a VC3D menu action or publish a surface.
- For troubleshooting, run python -m unittest test_stripes test_corroborate in the folder containing the pinned June directory and tests.

## Reproduce the prediction-map experiment

This is a separate 2D pipeline. Use the [relay setup](relay/README.md) in a clean relay/ working directory through bash run.sh. Run these commands there. Keep a single copy of the meshes by symlinking both numeric directories from the parent if already fetched. Skip the mesh fetch step in that case.

```bash
export PYTHONPATH=.. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest test_links test_region
python crossings.py
python review_links.py tiles
python gallery.py tiles
(
  set -e
  export PG_EXTRA_CONTROL=1
  python register.py
  python relay.py
  python extra_support.py
  python crossings.py
  python extended.py
)
```

Compare generated CSVs to [crossings](relay/evidence/crossings.csv), [extra](relay/evidence/extra.csv) and [extended](relay/evidence/extended.csv). The first two show 22-pixel tiles at three thresholds. Half averages the two estimates equally. The fallback decides at 128 even when scored at 96 or 160. The wider table lists each tile and method separately. Average mae and sum matched, missed and extra within each method. Tile positions are June ds8 coordinates. Relationships between neighboring tiles are unknown.

In tiles/index.csv each row identifies the first interior column and top row. In tiles/tiles.npz the images array has axes tile, method (original, linear, July, review), row, column. The two outer columns are observed. july_xy is the 26-pixel donor lookup even when the final choice was linear. Only the original 22-pixel core passes the earlier strict selection. The four added margin pixels use extrapolated donor coordinates. No mask exclusions are applied to this diagnostic. For manual exclusions use the existing 22-pixel select_region.py tool. Review tiles are never written into the original maps.

The viewer samples six indices per group at equal intervals sorted by column and row. Linear display pixels are rounded up to preserve the strict threshold. To rebuild the PDF run python study.py from paris4/ with ReportLab, Pillow and Liberation fonts installed at the Linux paths in the script. The manuscript contains manually curated measurements. Recheck them before updating the study.

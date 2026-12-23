# Reproduction notes

Use an unpacked copy outside a Git checkout on Linux x86-64. The scripts write locally and the benchmark drivers require Bash, git, curl, g++, Eigen 3, Ceres, glog, gflags, OpenCV core/imgproc and doctest headers. DEPS defaults to /usr with a Debian-style library layout. Use a fresh destination. Have several GB free for optional CT caches.

## Solver comparison

```bash
python -m pip install -r requirements-research.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash get-source.sh
bash build.sh reference
mkdir -p inputs
(cd inputs && bash ../example.sh)
python get.py
python evaluate.py
python audit.py
```

Source pinning uses baseline.sha256. The harness builds the upstream translation unit in up, the earlier patch in work, and guard-v2.patch in next. Both diffs apply independently to the baseline. The original solver source is adbc99aab32a9b3c960b4da54c25d2ccc8247433. The test file is pinned separately by blob. Compare generated scores.csv and audit.csv with evidence/. Numeric rounding can differ by toolchain. The two initial CSVs in evidence/ supply earlier locations. Negative shape IDs in the square set denote side length. The additional set uses the index within segment. The held-out locations share manuscripts with development and are not an independent clinical or statistical sample.

Run python sweep.py after evaluate.py for the exploratory search. This approximation uses V1 refusals and does not implement all production guards. Run python measure.py next (or up or work) for the warm batch timings. For separate Linux RSS checks use the following.

```bash
python -c "import numpy as np; a=np.load('local.npz'); q=a['p']; q[a['k']]=-1; q.tofile('batch.raw')"
python resource_check.py next
```

For fine-grid regression, install pyarrow and supply the ATLAS-15k parquet files listed by sample ID in bench/selection.csv to python bench/from_atlas.py. Run up/solver 48 48 and next/solver 48 48 with fresh.in as stdin. Save binary stdout separately and compare using cmp. The reference output matched all 126 grids byte for byte.

## Natural surfaces and CT

```bash
python export.py
python bench/fetch_ct.py
python natural.py
python atlas.py . example-ct
python bench/demo.py . example-ct figures
python bench/blocks.py
python signal_check.py
```

Natural CT uses 434 listed objects on PHerc0009B. The controlled signal test uses 581 additional raw blocks, about 1.14 GiB. Every cached download is checked against a manifest. The 12 PHerc1447 measurements have no complete reference. An absent file causes an unavailable result. Never substitute zero intensity. Run python paper.py to regenerate the note with Liberation fonts. The script uses the frozen evidence files.

Open Papyrus-Review.html in a browser with JavaScript enabled. A and B are randomly assigned per gap. Toggle the line, inspect five cuts, vote, then reveal. Choices remain in memory until the tab closes. Export votes as CSV before closing. Judgment is for review only. A small XY window may lack context. Randomization cannot prevent prior familiarity or deliberate inspection of the HTML source.

## Application boundary

The file test used vc_tifxyz2obj.cpp blob af3de97fd1a51852a2683d4283f22857720d2075. The store branch could not link against the older binary interface. The test rejected store arguments and removed unreachable store operations, used matching release surface headers and omitted an unused store-only declaration. No code in the file mesh processing or inpaint call was changed. Linked against Linux AppImage f7756c758c450880389ca0e48acc0d3a95b43099 dependencies and loaded either stock or revised libvc_inpaint. This is not a full main build. The mixed-version harness is not distributed.

For an independent integration test, build matching complete villa trees with and without guard-v2.patch, per upstream CONTRIBUTING.md. In separate directories run vc_tifxyz2obj INPUT OUTPUT.obj --inpaint --keep=100 on the three inputs, then repeat with --keep=25 on PHerc0211 and PHerc1447. To use objs.py put the pairs in a separate folder as up.obj and next.obj (PHerc0009B), up-0211-100.obj and next-0211-100.obj, etc. Compare face lists and coordinate shifts. Use python objs.py FOLDER. Only the direct file exporter was exercised. No registered store or interactive VC3D test is claimed.

The flattening experiment was separate. Set APP to the absolute AppRun path of the extracted release, then run bash show.sh with clean output paths. It exports already filled surfaces with --no-inpaint and runs flatboi at full retention for ten symmetric Dirichlet iterations. See the original logs under evidence/. Coverage loss in the flattened result remains unresolved.

After signal_check.py, run PYTHONPATH=. python bench/controlled.py to regenerate the controlled figure. Within each segment the script orders cases by absolute error reduction and takes index floor(n/2), then includes the worst change across segments. It displays each crop at its own reference contrast. The color map is fixed across rows. Review exports contain personal observations. Keep them outside any public tree.

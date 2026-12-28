# Learning to bridge missing stripes from intact parts of the same mesh

Lucas Lavor · 24 December 2026 · PHercParis4, 2.4 µm · Research preview

[Original problem #2923](https://github.com/ScrollPrize/villa/issues/2923) · [Comparator #3120](https://github.com/ScrollPrize/villa/pull/3120) · [Per-column measurements](evidence/results.csv) · [CT samples](evidence/ct43.csv)

The June w038–045 mesh interrupts line tracing at 43 recurring gaps. Its July successor covers a larger area with different surface coordinates. This experiment targets researchers who need to retain June coordinates. Prefer an intact release when it fits the task.

**Main result.** In July regions beyond the June depth range, on 94,067 eight-point runs accepted by both methods, mean position error fell from 1.227 to 0.993 voxel compared with the pinned cubic Hermite implementation. The number of errors above five voxels fell from 29,348 to 18,152. The broader model gives up coverage. For review the command defaults to a stricter subset.

![Actual CT over a June stripe and a separate controlled comparison](evidence/paris.png)

The upper left masks the full interpolation footprint between the last observed columns. The other views sample the original CT along estimated geometry. This figure uses the broad research mode. No CT intensities are generated. The lower row hides a neighboring intact strip, with error averaged across 37 depths. The representative window is centered near the longest run passing the July registration filter. It is a local illustration. No new letters are claimed.

## Start here

[English report](Paris4-Study.pdf) · [Offline reviewer](Paris4-Review.html) · [TIFXYZ command and reproduction](QUICKSTART.md) · [Stroke connections](relay/README.md#stroke-connections)

## Check each proposed point

After the setup and mesh download below, run these commands from this folder.

```bash
python -m unittest test_stripes test_corroborate
python apply_stripes.py checked --require-july
python benchmark_path.py > measured.csv
```

Both pinned releases are required for this option. It can be combined with an exclusion mask. Broad mode is incompatible. In checked/verification.csv, read the three flags from left to right. After the first false value, later stages are skipped and recorded as false. The zero-based start is the first missing column. The check only removes proposals. It never inserts July coordinates. On the June mesh, 39,406 selective runs passed the default checks, 22,744 also passed the rim check and 17,591 passed the entire path (140,728 vertices). Compare coverage before using this for line tracing.

We project four observed boundary points onto the July mesh using a nearest coarse seed and five local least-squares iterations. Each final bilinear cell must be in bounds with valid corners. Residual norms must be below eight voxels, the inner residual vectors must differ by less than three voxels and the projected span must be within 1.5 grid units of (0, 9). We seed the eight interior projections linearly between the two inner anchors. Each must stay within one grid unit of its seed and less than 2.5 voxels from the surface. Projected columns must increase strictly, including at the anchors. These are experimental tolerances. Nearby sheets can still agree.

### Equal-count controls

[Full results](evidence/path.csv) · [Benchmark script](benchmark_path.py)

Shift each June gap by −20, +20 and +40 columns into known data. Exclude incomplete targets. The predictor uses only context outside the eight withheld points. July is visible to the checker and shares the source scan. The +40 check was added after inspecting the first two offsets. Rows are spatially correlated. This evaluates selection on one mesh pair.

| Selection | Runs retained | Mean vertex error in voxels | Runs with peak error above 2 voxels |
| --- | ---: | ---: | ---: |
| Lowest learned risk | 52,741 | 0.3504 | 1,960 (3.72%) |
| Rim check then lowest risk | 52,741 | 0.3678 | 1,880 (3.56%) |
| Full path check | 52,741 | 0.3509 | 1,210 (2.29%) |

Counts match separately for each offset. The selected locations can differ. The full check reduced the frequency of larger misses at all three offsets. Mean error was slightly higher than risk ranking on the first two. The two-voxel threshold is descriptive. Actual gaps have no known target.

For a separate stress test we moved the right side of 10,000 patches along an estimated normal. At zero displacement the rim and path checks accepted 2,550 and 1,962 respectively. At +5 voxels they accepted 361 and 96, at −5 they accepted 411 and 90. These artificial shifts test sensitivity to disagreement. They cannot establish sheet identity, reading quality or the real false-positive rate. Review the original CT before relying on a repair.

## Use on a copy

Use a fresh copy of this folder on Linux with Python 3.12, about 6 GB free RAM and 3 GB disk. The fetch script downloads both public meshes, about 650 MiB total. Only the June mesh is required for the repair. Keep third-party code and generated files outside any publication checkout.

```bash
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash fetch.sh
python -m unittest test_stripes
python apply_stripes.py review
```

Open review/rows.csv and review/changes.tif alongside review/proposal.tifxyz. The archive must match the exact source hashes. Existing XYZ samples are preserved. Use --exclude protected.tif for an aligned mask. The command rejects protection inside its training area and blocks any proposal touching protection in its context. It does not read VC3D store exclusions. Do not register the copy automatically. Review sheet identity in CT. A rejected row remains open, which can interrupt a line.

The selective default proposed 39,406 of 89,442 runs, or 315,248 vertices, across all 43 columns of recurring gaps. The original has 43 distinct stripe starts, each with many separate row runs. Sixty short edge sites and other damage are outside scope. The research flag --research-broad ignores the learned risk cutoff. It proposed 88,880 runs (711,040 vertices) versus 89,252 runs for #3120 on these same 89,442 candidates. The two methods overlap on 88,779 runs. The benchmark uses our own row-level definition and counts, which differ from the PR description.

## How it works

1. Train only on June columns 0–4399. Draw 80,000 candidate row locations with replacement using seed 24. Keep intact neighborhoods. Predict eight residuals from a nine-step straight chord using six observed columns per side and transverse differences at distances 1, 2 and 4. Fit a shared linear map for XYZ by ridge least squares with unit regularization. The 48 by 8 coefficient matrix is learned locally. None of the eight target columns supplies features.
2. Estimate maximum point error per run from the norms of the 48 input vectors with 32 extremely randomized trees. This uses a separate seed and 40,000 candidate locations in the same region. Training samples may overlap. The score ranks risk and has no probabilistic guarantee.
3. Reject extreme input residuals, chord lengths outside 150–204 voxels, steps outside 13–27, reversals and nonpositive outputs. Selective mode also requires a predicted maximum error below one voxel. A prediction below one does not guarantee actual error below one.
4. July data, CT intensities and ink labels are absent from fitting and inference. July supplies a separate evaluation on withheld geography and a consistency check for June gaps.

## Controlled tests

All comparisons use identical accepted runs, eight nodes each. Errors are Euclidean distances in voxels. Counts in the last column are individual nodes. The reference is an archived mesh with simulated deletions. Rows within a stripe are correlated.

| Set and mode | Paired runs | Hermite mean | Guard mean | Nodes above 5, Hermite → Guard |
|---|---:|---:|---:|---:|
| June +20 columns, broad | 88,710 | 1.038 | 0.918 | 19,034 → 15,112 |
| June −20 columns, broad | 88,399 | 1.023 | 0.911 | 18,552 → 15,311 |
| July outside June depth, broad | 94,067 | 1.227 | 0.993 | 29,348 → 18,152 |
| July outside June depth, selective | 33,331 | 0.568 | 0.442 | 661 → 139 |

Both June offsets improved mean error in all 43 column groups in broad mode. July uses every hundredth column starting at 36, requiring every context and target depth below 27,000 or above 69,000, beyond the June bounding box. Among 96,165 eligible July runs, Hermite accepted 95,333 and Guard broad accepted 94,141. Guard improved the mean in all 92 paired July column groups. The selective comparison conditions on Guard's own filter and covers only 34.7% of July candidates. July is another part of the same manuscript. Generalization to other papyri is unknown.

## Real gaps and the CT endpoint

Match four observed June boundary points to July using a spatial index followed by local bilinear inversion. Require four residuals below two voxels and an endpoint separation between six and twelve July grid steps. Interpolate July UV using endpoint tangents. Measure absolute displacement along the local July normal. This is a consistency proxy, sensitive to registration, shared source errors and winding ambiguity. Only 28,464 of 89,442 real runs passed registration.

| Mode | Comparable runs | Hermite | Guard | Columns improved |
|---|---:|---:|---:|---:|
| Broad | 28,329 | 0.906 | 0.832 | 43/43 |
| Selective | 16,121 | 0.725 | 0.692 | 35/43 |

For the CT test, select the middle jointly accepted +20 control row for each column group. Compare eight nodes at 37 depths along a common rim normal with the intact CT sample. Mean absolute grayscale error was 7.532 for the PR and 6.958 for Guard. Guard won 31 of 43 comparisons. The image above uses a separate dense render with local normals. Its larger local improvement should not be extrapolated.

## Additional CT controls

![Three XY slices at the fourth withheld point, with both predictions projected](evidence/ct_examples.png)

[Per-row data](evidence/ct_path.csv) · [Sampling](ct_path.py) · [Recheck and render](ct_examples.py)

Use only the 207 CT blocks already pinned for the 43 center rows. Search up to 12 rows on either side of each center. Require valid targets, both broad predictions and complete interpolation support for all three 8 × 37 sample grids, with a nonconstant reference. The observed intensity error is the mean absolute difference from sampling the same CT at the known withheld geometry. Lower is better. All 43 original center results were reproduced. Excluding those centers gives the following comparison.

| Weighting | Hermite #3120 | Guard broad | Guard wins |
|---|---:|---:|---:|
| Each additional row | 7.743 | 6.953 | 94/133 |
| Each represented stripe | 7.785 | 7.084 | 26/38 |

The 10.2% reduction uses equal row weights. Block availability selects nearby locations and adjacent rows are correlated. These observations do not establish performance on a new scroll, natural gaps or ink. The images use the 10th, 50th and 90th percentiles of the per-row improvement. Each shows the fourth point on a fixed XY slice rounded to the reference Z. The two depth offsets are relative to the unrounded reference. The left panel shows both estimates missing the target. No cross-section alone establishes winding identity.

**Separate July check.** Of all 176 measured runs, 47 passed the default risk cutoff and 11 passed the optional check across five stripes. Keeping the same number per stripe from those 47 by lowest risk gave Guard MAE 3.836 versus 4.090 with the July check. We found no CT advantage for that filter here. Its geometric tail result above uses a different endpoint.

After the full reproduction below, run the following from this folder. Only the files listed in ct.sha256 are used. In the CSV, path is the cumulative selective and July decision. The first missing column is zero-based.

```bash
sha256sum -c ct.sha256
python ct_path.py > ct_path.csv
python ct_examples.py
```

## Where it fails

We displaced the right side along a local normal for 1,000 randomly chosen broad-accepted June contexts. Each entry is the count still accepted.

| Offset in voxels | 0 | 10 | 20 | 40 | 80 | 200 |
|---|---:|---:|---:|---:|---:|---:|
| Broad | 1000 | 1000 | 1000 | 999 | 982 | 0 |
| Selective | 460 | 155 | 7 | 0 | 0 | 0 |

**Broad mode can bridge unrelated layers.** Even selective mode misses subtle jumps. This tool cannot verify sheet identity. The worst paired broad error on the June −20 control worsened from 45.07 to 47.91 voxels. The full July test still has 18,152 errors above five voxels on paired broad predictions. No operator time, UV improvement, ink AP improvement or improved legibility has been established.

## Reproduction and credits

After the mesh download, inspect the [pinned comparator](https://github.com/ScrollPrize/villa/blob/beae556abbed2cfef86d4954eeef830610ce3239/vesuvius/src/vesuvius/tifxyz/stripe_repair.py) separately. Download the single file as stripe_repair.py from that revision. The script checks its digest before execution. Only the standalone comparator needs that file.

```bash
curl -fsSL https://raw.githubusercontent.com/ScrollPrize/villa/beae556abbed2cfef86d4954eeef830610ce3239/vesuvius/src/vesuvius/tifxyz/stripe_repair.py -o stripe_repair.py
bash reproduce.sh
```

Compare results.csv, ct43.csv and paris.png to evidence/. This also downloads public CT blocks and checks the original local block hashes. Tested with NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Minor numeric differences are possible. The panel uses the Hermite formula directly. The paired tables and 43 CT controls execute the pinned PR.

Credit to the reporter of #2923 and authors of #3120. Data and CT imagery from the [Vesuvius Challenge](https://scrollprize.org/data), PHercParis4 scan 20260411134726, June 23 and July 1 meshes. Derived panels and analysis by Lucas Lavor. See [attribution and license](../NOTICE.md). No third-party implementation or raw volume is bundled. AI-assisted research preview.

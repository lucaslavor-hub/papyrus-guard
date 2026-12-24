# Learning to bridge missing stripes from intact parts of the same mesh

Lucas Lavor · 24 December 2026 · PHercParis4, 2.4 µm · Research preview

[Original problem #2923](https://github.com/ScrollPrize/villa/issues/2923) · [Comparator #3120](https://github.com/ScrollPrize/villa/pull/3120) · [Per-column measurements](evidence/results.csv) · [CT samples](evidence/ct43.csv)

The June w038–045 mesh interrupts line tracing at 43 recurring gaps. Its July successor covers a larger area with different surface coordinates. This experiment targets researchers who need to retain June coordinates. Prefer an intact release when it fits the task.

**Main result.** In July regions beyond the June depth range, on 94,067 eight-point runs accepted by both methods, mean position error fell from 1.227 to 0.993 voxel compared with the pinned cubic Hermite implementation. The number of errors above five voxels fell from 29,348 to 18,152. The broader model gives up coverage. For review the command defaults to a stricter subset.

![Actual CT over a June stripe and a separate controlled comparison](evidence/paris.png)

The upper left masks the full interpolation footprint between the last observed columns. The other views sample the original CT along estimated geometry. This figure uses the broad research mode. No CT intensities are generated. The lower row hides a neighboring intact strip, with error averaged across 37 depths. The representative window is centered near the longest run passing the July registration filter. It is a local illustration. No new letters are claimed.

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

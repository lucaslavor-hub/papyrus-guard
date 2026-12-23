# A paired scale test on ATLAS-15k

Lucas Lavor · December 23, 2026 · Supplement to the original v2 submission

[Case results](evidence/atlas_scale.csv) · [Prior work and PRs](PRIOR-WORK.md) · [Dataset](https://huggingface.co/datasets/Qualzz20/ATLAS-15k)

## Which routine fits which grid?

Each row contains the same 227 patch IDs. Values are the mean across holes of the mean Euclidean error per hidden XYZ point, in source voxels. The competitor column reports complete fills only.

| Stride | Approximate spacing | Stock | V1 | V2 | Koiter #3090 | Koiter complete |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 0.2042 | 0.2042 | 0.2042 | 0.1291 | 227/227 |
| 8 | 16 | 1.7735 | 1.3262 | 1.3091 | — | 0/227 |
| 10 | 20 | 2.3464 | 1.7233 | 1.7277 | — | 0/227 |

Stock and both Guard builds filled all 681 masks. At native spacing, V2 returned the stock array unchanged in every case. Koiter beat stock on 203 of 227. The pinned Koiter call declined all 454 coarse cases. This is a coverage difference. There is no paired coarse accuracy estimate against Koiter. The experiment uses the direct function with default settings, without a second solver on refusal.

Across both coarse strides V2 beat stock on 351 cases and lost on 103. Mean error went from 2.05995 to 1.51840 voxels, down 26.29%. V1 averaged 1.52478 and slightly beat V2 at stride 10. Most of the gain came from the original approach. Twelve of 13 manuscript means improved. PHerc0483B worsened by 9.5% on just two patches with two coarse masks each.

![Worst, median and best changes at stride ten, ranked by stock minus V2](evidence/atlas.png)

Each square shows just the hidden nodes. Lighter colors indicate larger errors. At stride 10 the largest regression is on PHerc0175A, from 1.104 to 3.144. Color saturates above eight voxels. Derived measurements by Lucas Lavor on ATLAS-15k by Samir Lerognon, using Vesuvius Challenge surfaces. See [rights](NOTICE.md).

## Local shape is a separate endpoint

For each horizontal or vertical edge touching a hidden node, measure the absolute value of predicted length divided by reference length minus one. Count each edge once and average within each gap, then across gaps. This measures deviation from the traced grid, which can itself be irregular.

| Coarse set | Method | XYZ error | Mean relative length error |
|---|---|---:|---:|
| ATLAS, 454 | Stock | 2.060 | 0.717% |
| | V2 | 1.518 | 0.852% |
| | V2 + experimental relaxation | 1.494 | 0.738% |
| Earlier development, 189 | Stock | 2.170 | 0.693% |
| | V2 | 0.859 | 0.464% |
| | V2 + experimental relaxation | 0.903 | 0.556% |

V2 improved the edge measure in only 102 of 454 ATLAS comparisons. We explored 1, 3, 6, 12, 24 and 48 iterations nudging missing points toward the median observed edge length along each axis. Each update sums incident length residuals times edge direction, scaled by 0.2. At 24 iterations the ATLAS edge error nearly leveled off. Both metrics worsened versus V2 on the earlier data. This post hoc experiment stays outside the repair path. None of these measures establishes better UV flattening, sheet identity, ink recovery or reading.

## Sampling and limits

Five local ATLAS-15k parquet shards in order 00, 03, 06, 13, 16. Exclude exact IDs from bench/selection.csv. Take the first 24 eligible unique patches per scroll or all if fewer. Require three centered 24 by 24 grids of finite nonnegative coordinates. Subsample without smoothing. Cycle through centered square holes of side 4, 6, 8 per manuscript. All four calls receive identical damaged arrays within each case. The physical footprint increases with stride. These are artificial holes in real traces, not matched physical tears or independent manuscripts. Nearby patches may overlap. No statistical independence or fully unseen corpus is assumed.

## Reproduce

Follow the solver setup in [REPRODUCE.md](REPRODUCE.md) through evaluate.py. Use the same library path for the competitor. The Koiter source pin is 2182494f6ac5222f10158f51f6797e8ea2388b5a. Obtain the five parquet files from the dataset, name them as below and check the hashes. No raw scans are bundled.

```bash
python -m pip install pyarrow
bash assay/competitor.sh
sha256sum -c evidence/atlas_shards.sha256
python atlas_scale.py shard00 shard03 shard06 shard13 shard16
python atlas_figure.py shard00 shard03 shard06 shard13 shard16
python stress_probe.py
```

Compare atlas_scale.csv with evidence/atlas_scale.csv using the ID, stride and tile digest. Expect small numerical differences across builds. The stress probe requires both generated NPZ files. The figure recomputes the six predictions and checks their means.

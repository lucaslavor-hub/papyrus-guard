# Papyrus Guard

**Lucas Lavor · Experimental repair of small gaps in coarse TIFXYZ surfaces**

Papyrus Guard estimates missing XYZ coordinates from a two-cell rim. It is intended for copy-based inspection before exporting a coarse papyrus mesh. A gap can represent a missing sheet, an intentional exclusion or a segmentation failure. No geometric interpolator can distinguish these reliably from the boundary alone.

[Research note](Papyrus-Guard-v2.pdf) · [Case data](evidence/audit.csv) · [Reproduction](REPRODUCE.md) · [Attribution](NOTICE.md)

[Download the offline comparison](Papyrus-Review.html) and open it in a browser with JavaScript enabled. The 33 natural gaps each have five matching CT slices. Save your observations locally before closing.

![Matched CT cuts and interpolated profiles on PHerc0009B](evidence/natural.png)

PHerc0009B, scan 20250521125136. The yellow line crosses both the inferred span and the adjacent rim. Teal marks the gap, orange indicates dark profiles. Rows show selected examples, including adverse cases. The screening decisions printed in the figure are a separate CT diagnostic. Neither executable runs that diagnostic automatically. Adapted from Vesuvius Challenge data by Lucas Lavor, CC BY-NC 4.0 where applicable.

## Try a repair on a copy

Use Python 3.11+ in a clean virtual environment. The example downloads one public mesh from Vesuvius Challenge. No model, GPU, credentials or paid service is required.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
bash example.sh
python papyrus_guard.py public.tifxyz proposal
```

Expected for this segment: 3,098 proposed nodes across 33 of 35 enclosed holes. Inspect proposal/review.csv and proposal/changes.tif. The original XYZ files are read only. The output proposal/proposal.tifxyz is a loose grid for review. Do not import it into a registered store without checking metadata, masks and identity. Exporting an existing segmentation into a plain grid can lose deliberate exclusions. For a matching 2D TIFF use `--exclude protected.tif`. Any nonzero pixel in the box including its rim blocks the entire proposal. Supply an aligned export of all protected regions. The CLI does not resolve store records, sidecars or coordinate transforms. Retain the source and review the inferred layer in CT.

## Two ways to handle uncertainty

- **Python** writes a copy and leaves a hole open if the local geometry fails checks. It also checks the known rim and supports explicit exclusion. In a post hoc analysis it abstained on 11 of 269 new masks, including all three with errors above 100 voxels. One accepted point still missed by 45.95 voxels.
- **C++** in [guard-v2.patch](guard-v2.patch) tries a local solve inside the existing inpaintSurfaceHoles routine. It retains the upstream Ceres fallback on refusal. The patch is experimental. It does not add protection for store masks or alter the GUI button. Avoid applying the historical patch together with this candidate.

## Measured recovery on real grids with simulated holes

Mean distance per gap, in source voxels. Lower is better. The table includes every fallback. V1 is the previous coarse patch and V2 is the revised C++ candidate.

| Set | Cases | Stock | V1 | V2 |
|---|---:|---:|---:|---:|
| Transferred masks used for tuning | 96 | 2.305 | 1.042 | 0.964 |
| Squares used for tuning | 93 | 2.030 | 0.818 | 0.750 |
| Additional rotated masks | 269 | 4.069 | 2.360 | 2.214 |

The last set covers eight segments from seven familiar papyri, including a separate w058 segment. PHerc0306B contributes the worst errors. The worst point is unchanged at 233.56 voxels. On development CT windows, mean absolute intensity error fell from 17.13 to 7.64 across 84 complete pairs. The 12 unavailable windows remain blank. The CT result is a sampling proxy. It does not demonstrate better reading.

![Matched sampling on the seven development segments and the worst observed intensity regression](evidence/controlled.png)

## Natural gaps and downstream limits

On real grids the file exporter changed 3,098 vertices on PHerc0009B, six on PHerc0211 and 103 on PHerc1447. Faces were identical in each comparison. The file-mode experiment used a restricted build with release libraries. On PHerc0009B the staged flatboi run returned **28 fewer valid samples**. Aggregate CT darkness is also dominated by one gap. No gain in flattening, labor saved or newly readable text has been shown.

The next useful evidence is a matched human review of layer continuity and correction time. Provide a scan ID, grid coordinates, matching XY slice and command when reporting a failure. Avoid posting private scan data or unreviewed interpretations.

AI-assisted research preview. See NOTICE.md for the distinction between original code, upstream changes and imagery.

# Papyrus Guard

**Lucas Lavor · Experimental repair of small gaps in coarse TIFXYZ surfaces**

Papyrus Guard estimates missing XYZ coordinates from a two-cell rim. It is intended for copy-based inspection before exporting a coarse papyrus mesh. A gap can represent a missing sheet, an intentional exclusion or a segmentation failure. No geometric interpolator can distinguish these reliably from the boundary alone.

[Research note](Papyrus-Guard-v2.pdf) · [Case data](evidence/audit.csv) · [Reproduction](REPRODUCE.md) · [Attribution](NOTICE.md)

[Download the offline comparison](Papyrus-Review.html) and open it in a browser with JavaScript enabled. The 33 natural gaps each have five matching CT slices. Save your observations locally before closing.

![Matched CT cuts and interpolated profiles on PHerc0009B](evidence/natural.png)

PHerc0009B, scan 20250521125136. The yellow line crosses both the inferred span and the adjacent rim. Teal marks the gap, orange indicates dark profiles. Rows show selected examples, including adverse cases. The screening decisions printed in the figure are a separate CT diagnostic. Neither executable runs that diagnostic automatically. Adapted from Vesuvius Challenge data by Lucas Lavor, CC BY-NC 4.0 where applicable.

## PHercParis4 study and offline demonstration

[Read the five-page report](paris4/Paris4-Study.pdf) · [Download the HTML reviewer](paris4/Paris4-Review.html) · [Generate a Villa review copy](paris4/QUICKSTART.md)

The review combines CT controls and predicted stroke connections in real gaps. On 1,704 simulated gaps 26 pixels wide, the fallback preserved linear connectivity at threshold 128 by design while reducing prediction intensity MAE from 18.99 to 11.53. Physical ink remains unverified.

## December 28 · CT sampling on 133 additional controls

[XY slices and methods](paris4/README.md#additional-ct-controls) · [All 176 measurements](paris4/evidence/ct_path.csv)

On neighboring withheld rows of PHercParis4, broad Guard reduced mean absolute CT intensity error from 7.743 to 6.953 versus the pinned #3120 Hermite comparator. It improved 94 of 133 rows. These are local controls from the same scan. The optional July check has limited CT coverage.

## December 28 · Check the entire eight-point repair

[Optional July check](paris4/README.md#check-each-proposed-point) · [Results](paris4/evidence/path.csv)

For PHercParis4 June coordinates, use `--require-july` to leave uncertain rows open. With equal numbers of withheld runs retained, 1,210 had a point more than two voxels off, compared with 1,960 when ranking by learned risk alone. Mean errors were nearly identical. The check retained 17,591 of the default 39,406 proposals at actual gaps.

## December 28 · Choose where July samples may appear

[Export a region with exclusions](paris4/relay/README.md#export-a-region) · [Classifier consistency](paris4/relay/consistency/README.md) · [Paired data](paris4/relay/consistency/scores.csv)

Keep disputed areas untouched while inspecting other parts of the same stripe. The exporter writes a new crop, a mask and the source coordinates of each transferred pixel. It leaves the underlying maps unchanged.

On 757 windows around simulated gaps, the relay preserved the intact classifier's top choice in 709 cases versus 683 for linear interpolation. The improvement persisted in all four non-overlap checks. This measures consistency on one scroll. Human reading benefit remains unknown.

## December 24 · Cross-release ink review

[Method, controls and reproduction](paris4/relay/README.md) · [Column-level results](paris4/relay/evidence/strict-comparison.csv)

A researcher working in the June PHercParis4 coordinates can now inspect July ink predictions inside missing bands and look up the source of each transferred pixel. On a separate horizontal control, strict selection lowered mean absolute prediction error by 25.7% compared with straight interpolation, on 17.6% of eligible runs. Unfiltered transfer performed worse. Fixed-pitch line detection found 96 tracks before and after. No new reading is claimed.

![PHercParis4 inspection preview](paris4/relay/evidence/preview.png)

## December 24 · PHercParis4 stripe repair

[Read the experiment and run the tool](paris4/README.md) · [Per-stripe results](paris4/evidence/results.csv) · [CT checks](paris4/evidence/ct43.csv)

A separate repair for [villa #2923](https://github.com/ScrollPrize/villa/issues/2923) learns eight-column bridges from intact parts of the June mesh. On a different region of the July surface, 94,067 simulated runs accepted by both broad mode and [PR #3120](https://github.com/ScrollPrize/villa/pull/3120) show a 19.1% reduction in mean position error and 38.1% fewer point errors above five voxels. Broad mode accepts too many artificial sheet jumps. The default selective mode leaves 56% of the real June runs open for review. Better reading remains unproven.

![Real stripe and neighboring control, PHercParis4](paris4/evidence/paris.png)

## December 23 supplement

[Scale comparison](SCALE.md) · [Related awards and villa PRs](PRIOR-WORK.md) · [Original submission snapshot](https://github.com/lucaslavor-hub/papyrus-guard/tree/7be082a64d5c9e4daab41a71b00f1f685172501e)

On 454 simulated coarse gaps from ATLAS-15k the unchanged C++ candidate reduced mean position error by 26.3% versus stock. Mean edge-length error increased from 0.717% to 0.852%. On 227 fine cases Koiter performed better. The full report includes refusals and regressions.

![ATLAS-15k error maps, largest loss through largest gain at stride 10](evidence/atlas.png)

## Try a repair on a copy

Use Python 3.11+ in a clean virtual environment. The example downloads one public mesh from Vesuvius Challenge. No model, GPU, credentials or paid service is required.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
bash example.sh
python papyrus_guard.py public.tifxyz proposal
```

Expected for this segment: 3,098 proposed nodes across 33 of 35 enclosed holes. Inspect proposal/review.csv and proposal/changes.tif. The original XYZ files are read only. The output proposal/proposal.tifxyz is a loose grid for review. Do not import it into a registered store without checking metadata, masks and identity. Exporting an existing segmentation into a plain grid can lose deliberate exclusions. For a matching 2D TIFF use `--exclude protected.tif`. Any nonzero pixel in the box including its rim blocks the entire proposal. Supply an aligned export of all protected regions. The CLI does not resolve store records, sidecars or coordinate transforms. Retain the source and review the inferred layer in CT.

## Make a selective copy after reviewing PHerc0009B

For the example grid only, choose A or B in the offline viewer, click **Reveal after voting** to lock each decision and save the CSV. Inspect the method column. Run this command only if you want the locked Guard v2 picks proposed on a fresh copy.

```bash
python papyrus_guard.py public.tifxyz selected-copy --review PHerc0009B-review.csv
```

A Stock pick leaves the hole open, as do missing, unlocked, similar, unclear or rejected votes. The command never imports Stock geometry. Existing geometry checks and --exclude still take priority. The reader checks the decoded grid digest, gap and slice identifiers, duplicate votes and A/B mapping. CSV files can be edited. Use your own trusted export. The digest identifies coordinates only. Check scan metadata and exclusions separately.

Run python -m unittest -v with the example grid in inputs/public.tifxyz to include the three integration tests. A simulated locked pick for gap 2 changes exactly 36 points. Protecting it changes zero. On the full grid all 3,098 Python proposals matched the C++ v2 coordinates in this build. These are software checks. No human votes have been collected here.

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

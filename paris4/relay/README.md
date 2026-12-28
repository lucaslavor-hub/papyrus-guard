# Recovering missing ink predictions across two surface releases

Lucas Lavor · PHercParis4 · December 24, 2026

[Control data](evidence/strict-comparison.csv) · [Shift tests](evidence/strict.csv) · [Layer checks](evidence/safety.csv) · [Parent experiment](../README.md)

When a June annotation has to keep its original coordinates, a blank vertical band can hide a stroke. This experiment takes existing July model predictions back into that June coordinate system. It creates a separate inspection image, a mask and a source lookup for every proposed sample. The original images and meshes stay untouched. Both releases refer to the same physical scan. The predictions can share errors.

![June prediction and registered July samples, with an offline inspection control](evidence/preview.png)

The viewer ranks one illustrative crop per stripe by contrast, bright crossings and run length. These examples are deliberately selected. Only the 22 central pixels of accepted rows can change. Residual dark seams can remain. The images are model outputs, not transcripts. A transferred mark requires checking against CT and other evidence before interpretation.

## Stroke connections

[Open the reproduction guide](../QUICKSTART.md) · [Read the paper](../Paris4-Study.pdf) · [Download the offline demo](../Paris4-Review.html)

On 1,512 complete real-gap tiles, both reconstructions linked the same nonempty set of border runs in 231 tiles. They disagreed in 25 and found no links in 1,256. The 22-pixel review left dark margins that obscured the original borders. This exploratory version extends donor sampling two pixels on each side and compares 16-row tiles with 26 hidden columns. The two outer columns remain observed.

![June, linear, transfer and review choice for three tiles](evidence/examples.png)

Rows show agreement on a crossing, disagreement and no crossing. An eight-connected path above 128 must connect the same pair of border runs. When the sets disagree, the review uses linear interpolation. Its equality to the linear connection score at 128 is intentional. On 1,704 wider control tiles it matched 517 reference links with 27 extra links. Direct transfer matched 478 with 13 extra. Agreement between model maps cannot prove a physical mark or a word. The wider evaluation reuses the additional control locations after margin inspection.

## Export a region

After running the setup below, use June ds8 pixel coordinates, with the origin at the upper left. Rectangles are left, top, right, bottom. The right and bottom edges are excluded.

```bash
python select_region.py review-area --box 11500 400 12300 1400 --exclude 11672 500 11694 630
python -m unittest test_region
```

Repeat --exclude for any areas under dispute. The example retains 12,372 of 12,988 strict samples. Excluded pixels retain their original June values. Use a new destination directory. An empty selection is rejected.

Compare original.png with review.png. White in mask.png marks all transferred pixels, including any whose intensities happened to match. In source.npz the arrays june_x and june_y give global integer positions and july_xy gives the corresponding floating point donor coordinates. The box and exclusions arrays record the requested policy. This command never edits the source mesh or maps. Use the pinned inputs and strict-provenance.npz from the same run.

[See the 757-window test and its overlap checks](consistency/README.md).

## Test with known answers

Move each missing band to an intact position in the June image. Withhold its central 22 downsampled pixels. Only the geometry of the rim and the observed image flanks are used to select and map the band. Compare the July transfer with straight interpolation between the two nearest observed June pixels. Position and intensity comparisons refer to different quantities.

Mean absolute error on a 0–255 scale within each strict selection, weighted equally by pixel. Each row-run contributes 22 pixels. A column win means lower mean error over that column's selected rows.

| Offset in mesh columns | Eligible row-runs | Strict selection | Linear | Transfer | Columns won |
|---|---:|---:|---:|---:|---:|
| +20 | 207,782 | 43,271 | 15.92 | 9.82 | 38/42 |
| −20 | 206,729 | 46,493 | 15.53 | 10.21 | 42/43 |
| +32 | 208,635 | 48,263 | 16.12 | 10.12 | 41/43 |
| −32 | 208,573 | 47,514 | 15.94 | 9.91 | 40/43 |
| −4,400 | 156,717 | 27,611 | 15.01 | 11.15 | 36/43 |

The first four offsets informed development. The last offset was run after fixing the filter, in a different horizontal region of the same June mesh. No learned 3D repair weights enter the transfer. On that last control the relative reduction was 25.7% on 17.6% of eligible runs. Intersection over union for pixels above 128 rose from 0.866 to 0.875. Pixel agreement measures prediction fidelity, not physical ink accuracy.

**Selection is essential.** On all 156,717 geometrically eligible far-control runs, unfiltered transfer was worse than interpolation (13.14 versus 11.05). The strict filter favors distinctive structure and can reject valid but uniform regions. Neighboring rows and offsets are correlated. See [all raw means](evidence/maps.txt) and [broader selection](evidence/comparison.csv). Empty fields indicate an unknown target or no selected rows.

## How a pixel gets into the preview

1. Locate the four known June mesh points bracketing the hole in the July mesh using a spatial index and local bilinear inversion. Limit the 3D residual to eight voxels and require a similar grid direction and span. Interpolate only between compatible row anchors separated by at most 20 mesh rows.
2. Convert between a 20-voxel mesh step and an 8-voxel prediction step at pixel centers. Interpolate July coordinates between anchors. Bilinearly sample the published July image.
3. Compare two flanks, each 18 pixels wide, excluding the hidden pixels. The broader filter requires a 21-row local error below 30 and an advantage above 15 over a vertically shifted control at +125 pixels. Each run must also match the actual June mesh validity on both bracketing rows.
4. Strict mode adds a 101-row neighborhood test with more than half its geometry supported. Mean flank error must be below 18. Each competing vertical shift of ±6 and ±12 rows must have error greater than 1.2 times the local error plus one. This suppresses ambiguous matches. Values were chosen during exploratory development.
5. On the 43 real bands the broad filter selected 95,450 of 192,446 eligible row-runs. Strict mode selected 33,022 (17.2%) across all 43, or 726,484 pixel positions. Eligible counts exclude unregistered runs. No known June target exists for those positions. verify.py checks every registered value against the archived July image and every unmasked value against June.

## Robustness and downstream limits

In a deliberate misregistration test we moved the July image vertically while holding geometry fixed. For an eight-pixel shift in one direction, broad acceptance fell from 103,399 to 73,774 and strict acceptance from 36,013 to 230. At four pixels, strict mode still accepted 5,995. These counts use 207,550 candidate rows before the final mesh-mask check. This is an artificial stress test. It cannot certify any individual prediction. See [broad counts](evidence/shifted.csv).

The separate 3D test checks the July residual on both sides of a June gap. A residual vector difference under three voxels is required in addition to the geometry checks. On 10,000 broad-accepted contexts, the earlier selective method accepted 4,414 unshifted runs and 1,483 with a +10 voxel normal displacement. Requiring July corroboration too gave 2,550 and 34 respectively. At +5 voxels, 361 still passed both gates. This is an experimental veto with lower coverage. It does not change the parent solver. The simulation adds a displacement to the right side only.

Apoorv Darshan's [inkwind](https://github.com/apoorvdarshan/inkwind) generated 96 candidate tracks in June. We sampled those tracks densely rather than using the sparse export step. A crossing needs valid bilinear support and no 3D step greater than 96 voxels. Across 539 candidate crossings, the original mesh supported 50, inkwind linear bridging 537, [#3120](https://github.com/ScrollPrize/villa/pull/3120) 538, Guard broad 537 and Guard selective 249. The geometric test shows no advantage over the PR on this endpoint. See [crossing logs](evidence/lines.txt). Columns are attempted crossings, continuous crossings, valid samples, all samples, whole continuous tracks, then tracks intersecting stripes and tracks passing every tested crossing.

At fixed pitch 86, inkwind retained 96 tracks before and after transfer. Total lengths in pitch units were 765.59 original, 766.92 broad and 765.38 strict. The automatic pitch changed under broad transfer, so we use the fixed-pitch test for comparison. **No additional readable line or word has been established.** [Fixed settings](evidence/fixed.txt)

## Run outside the checkout

Use a fresh working copy of the parent paris4 directory on Linux. Install the parent requirements and opencv-python-headless. Run the following from inside the copied relay directory. Allow several GB of memory and free disk. Downloads include two meshes and two prediction images. No API key or training service is required.

```bash
python -m pip install -r ../requirements.txt opencv-python-headless
bash ../fetch.sh
bash fetch.sh
bash run.sh
```

Open Paris4-Ink-Review.html offline. Select a stripe, move the row slider and toggle the mask. The viewer reports the July coordinates of the central sample. strict-provenance.npz contains the full XY lookup per pixel, indexed by June row and start column. strict-mask.png identifies proposals, strict-overlay.png is the preview. The files without the strict prefix are exploratory. Keep all output files separate from model labels, segmentation stores and the original prediction images. Use a new working directory for each run.

Optional tests require the parent safe0.npz and pr0.npy generated by the parent reproduction script. Link or copy them into this directory. Inspect the two inkwind scripts separately before execution. The scripts are pinned and checked before the optional tests.

```bash
for f in prototype_lines.py export_pcl.py; do
  curl -fsSL "https://raw.githubusercontent.com/apoorvdarshan/inkwind/d2065ea894522ca7b06735494f32d8fb551b7b37/$f" -o "$f"
done
bash optional.sh
```

Source data from the [Vesuvius Challenge](https://scrollprize.org/data), PHercParis4 CT scan 20260411134726, segments 20260623143441-w038-045 and 20260701183126-w038-045. Published new_canon_autoresearch_recipe predictions at ds8. Derived comparison and overlays by Lucas Lavor. [Data and licensing](../../NOTICE.md). AI-assisted experimental work, unreviewed by the project maintainers.

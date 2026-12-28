# Does transferring a stripe preserve the classifier's prediction?

Lucas Lavor · 28 December 2026 · [Relay method](../README.md) · [Paired scores](scores.csv) · [All results](summary.csv)

At a crossing between a proposed text line and a simulated missing stripe, the intact June map gives us a reference image. We measured how far a Greek letter classifier's output moved when part of that image was replaced by a linear interpolation, a registered July prediction or a July prediction displaced by 125 pixels vertically.

| Selection | Windows | Linear TV | Relay TV | Linear top matches | Relay top matches |
|---|---:|---:|---:|---:|---:|
| All | 757 | 0.0896 | 0.0586 | 683 | 709 |
| Disjoint, top down | 517 | 0.0910 | 0.0577 | 464 | 486 |
| Disjoint, bottom up | 517 | 0.0831 | 0.0550 | 466 | 486 |
| Disjoint, left to right | 525 | 0.0845 | 0.0581 | 476 | 493 |
| Disjoint, right to left | 525 | 0.0941 | 0.0582 | 465 | 490 |

The relay restored the intact top class where linear interpolation lost it in 54 windows. It lost agreement in 28 others. The displaced control matched 597 times. Lower total variation (TV) means better agreement with the intact prediction. These scores cannot establish that a person reads more text or that any individual letter is correct.

## Recheck in seconds

From this directory, with Python and NumPy, run

```bash
python analyze.py > /tmp/relay-check.csv
diff -u summary.csv /tmp/relay-check.csv
```

Each row of scores.csv gives the artificial offset, zero-based InkWind track, center x and y in June ds8 coordinates, three TV distances and three top-class agreement flags. No predicted text is needed. We averaged the three letterclass-v1 log probability vectors and renormalized over 24 classes. TV is half the sum of absolute probability differences.

The overlap test was designed after examining the first results. Each traversal retains the first window and skips later windows sharing any pixels with a retained window. The script checks the resulting rectangles pairwise. All four orders reduced TV by 31.18% to 38.21%. These are sensitivity checks on the same data. The subsets overlap each other and spatial correlations remain.

## Inputs and limitations

Both releases share one physical scan. The offsets are −4400, −20 and +20 in the registration experiment. For each accepted track crossing we use a 168 × 240 window and the strict selection from the relay. Only accepted rows of the central 22-pixel strip within 120 pixels of the center are changed. Linear values are truncated on assignment to uint8. All other pixels are preserved. The window must contain the equivalent of at least 45 accepted rows and 1,500 intact pixels above 128. The track and brightness screen use the intact image. This conditional experiment does not test finding lines through an unknown gap. Some windows include parts of several letters. Shared detector errors can persist.

## Regenerate from maps

Run the [parent setup](../README.md) through run.sh. Use its pinned InkWind script to run the first Python command in optional.sh. From the relay directory run

```bash
python consistency/generate.py coordinates-check
```

For full inference, obtain [Chase Hendrick's Scrolls](https://github.com/ChaseHendrick/Scrolls) separately. The original CPU run used Python 3.12, torch 2.9.1+cpu, torchvision 0.24.1+cpu and timm 1.0.30. Verify the three source files against reader.sha256. Review external code before running it. From the relay directory, set READER to the absolute path of scripts/letters in that checkout.

```bash
(cd "$READER" && sha256sum -c -) < consistency/reader.sha256
python "$READER/reader_api.py" fetch
python consistency/generate.py outputs --reader "$READER"
python consistency/analyze.py --derive outputs > new-summary.csv
```

The last command also writes regenerated.csv in the working directory. Floating point results can vary by platform. No language model was used. [Source credits and terms](../../../NOTICE.md).

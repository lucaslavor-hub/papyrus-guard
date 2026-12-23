from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor as C
from pathlib import Path
import pandas as pd

for n, f in [
    ("R", "Serif-Regular"),
    ("B", "Serif-Bold"),
    ("S", "Sans-Regular"),
    ("H", "Sans-Bold"),
]:
    fm.registerFont(
        TTFont(n, "/usr/share/fonts/truetype/liberation/Liberation" + f + ".ttf")
    )
c = Canvas("Papyrus-Guard-v2.pdf", pagesize=(595, 842))
c.setAuthor("Lucas Lavor")
c.setTitle("Guarded interpolation for coarse papyrus surfaces")
ink = "#162f3f"
teal = "#006b66"
muted = "#415c6a"
light = "#e9f3f1"


def rect(x, y, w, h, col):
    c.setFillColor(C(col))
    c.rect(x, y, w, h, fill=1, stroke=0)


def txt(x, y, s, font="S", size=10, col=ink):
    c.setFillColor(C(col))
    c.setFont(font, size)
    c.drawString(x, y, s)


def start(i, title, sub):
    global y
    rect(48, 795, 497, 2, teal)
    txt(
        48,
        806,
        "PAPYRUS GUARD     /     RESEARCH NOTE                                        DECEMBER  2026",
        "H",
        9,
        teal,
    )
    txt(48, 754, title, "B", 24)
    txt(48, 731, sub, "S", 11, muted)
    y = 703
    rect(48, 48, 497, 1, teal)
    txt(
        48,
        30,
        "LUCAS LAVOR     /     INDEPENDENT RESEARCH     •     PREPRINT",
        "H",
        8,
        muted,
    )
    txt(513, 30, f"0{i} / 06", "H", 9, teal)


def p(s, small=False):
    global y
    a = Paragraph(
        s,
        ParagraphStyle(
            "t",
            fontName="S" if small else "R",
            fontSize=9.6 if small else 12,
            leading=13.1 if small else 16.1,
            textColor=C(muted if small else ink),
        ),
    )
    _, h = a.wrap(497, 800)
    y -= h
    a.drawOn(c, 48, y)
    y -= 11


def head(s):
    global y
    y -= 16
    txt(48, y, s, "H", 13, teal)
    y -= 9


def box(s):
    global y
    y -= 36
    rect(48, y, 497, 32, light)
    txt(60, y + 10, s, "B", 12)
    y -= 12


def table(rows, x):
    global y
    for j, row in enumerate(rows):
        y -= 22
        rect(48, y, 497, 22, ink if not j else light if j % 2 else "#f5f7f8")
        for a, b in zip(x, row):
            txt(
                a,
                y + 7,
                str(b),
                "H" if not j else "S",
                9.3,
                "#ffffff" if not j else ink,
            )
    y -= 12


def end():
    print("remaining", int(y - 52))
    assert y > 50
    c.showPage()


start(
    1,
    "Guarded interpolation for papyrus meshes",
    "Lucas Lavor    •    Revised experiments    /    22 December 2026    /    Independent preprint",
)
head("Abstract")
p(
    "To render a papyrus from computed tomography (CT), an unwrapping pipeline maps points on a flat grid into a curved sheet. Missing coordinates leave a choice between interpolation and manual review. This study tests local interpolation at a grid step of roughly 20 voxels. We add a penalty for changes in curvature to an earlier second-difference estimator. A C++ implementation falls back to the existing Volume Cartographer routine [1]. A separate Python tool leaves questionable gaps open."
)
p(
    "On 269 additional synthetic gaps placed on real surfaces after model selection, the C++ revision reduced mean per-gap distance from 4.069 to 2.214 voxels. The earlier proposal reached 2.360. The improvement over stock was 45.6% and over the earlier proposal 6.2%. These are new locations on familiar papyri. They cannot establish performance on unseen manuscripts."
)
box(
    "269 paired locations      /      249 wins      •      8 ties      •      12 losses vs stock"
)
head("1    What changed since the first report")
p(
    "Earlier experiments considered ink classifiers, CT screening and adaptive selection. None established a reading gain. Here we isolate the geometry that feeds export. In 189 previous cases the first patch lost 16 times. Increasing the order of the smoothness penalty reduced losses to 10. Seven previous losses became wins and one new loss appeared. Those cases were used for tuning, so we report the subsequent 269 separately."
)
p(
    "The strongest limitation is shared by both versions. If a geometry check fails, preserving coverage can reproduce a catastrophic baseline error. All three test gaps containing an error above 100 voxels had identical mean errors for stock and the two patches. The optional review tool rejected all three. Its remaining worst error was still 45.95 voxels."
)
head("Mean 3D distance per hole on additional masks   /   voxels")
for name, x, col in [
    ("Stock", 4.069, muted),
    ("Earlier patch", 2.360, "#507c92"),
    ("Revision", 2.214, teal),
]:
    y -= 24
    txt(48, y, name, "H", 10)
    rect(148, y - 1, x * 79, 11, col)
    txt(155 + x * 79, y, f"{x:.3f}", "H", 10, col)
y -= 23
p(
    "AI-assisted implementation and writing. Independent author verification is pending. No reading, adoption or award claim is made.",
    1,
)
end()
start(
    2,
    "Curvature variation on a fixed grid",
    "02   /   Formulation and engineering decisions",
)
head("2.1    From elastic bending to a local solve")
p(
    "A spacing penalty controls neighbor distances. Two surfaces can have similar local lengths and different bending. Variational interpolation [2] suggests penalizing second differences of the coordinates. Here the mixed term is deliberately anisotropic. A second objective penalizes changes of those differences. This can stabilize an inferred bend across a gap, although sharp folds may be smoothed away."
)
p(
    "Let P be a rectangular array of XYZ vectors. Write D(i,j) for i forward differences horizontally and j vertically. For example, D(2,0) uses [1, −2, 1] and D(3,0) uses [−1, 3, −3, 1]. Mixed stencils are outer products. Let S(i,j) be the sum of squared Euclidean norms of D(i,j)P over complete stencil placements inside the two-cell padded rectangle."
)
box("E = S(2,0) + S(0,2) + 24 S(1,1) + 2 [S(3,0) + S(0,3)] + 12 [S(2,1) + S(1,2)]")
p(
    "For fixed known nodes K, unknowns U and the assembled normal matrix H = Dᵀ W D, solve H[U,U] P[U] = −H[U,K] P[K] for the three columns together. C++ uses Eigen sparse LDLT. Python uses SciPy sparse LU. The earlier patch used mixed weight 12 and no third differences. The revised weights were fixed after exploring the 189 development gaps. They are empirical and dependent on grid orientation and scale."
)
head("2.2    Two different decisions on refusal")
p(
    "Only default parameters, a known median edge of 15–25 voxels, an isolated interior component, at most 1,024 unknowns and a complete rim within 84 × 84 nodes qualify for the new C++ branch. It works on a copy, checks finite nonnegative coordinates after rounding, and restricts changed edge lengths to 0.25–2 times each axis median. Nonpositive dot products across affected triangles and neighboring quad normals trigger rejection."
)
p(
    "C++ reuses the original diffusion, harmonic initialization and Ceres refinement when the branch declines. Python instead retains missing values. It also screens known edges and accepts a user-supplied exclusion image. The stricter policy was assessed after inspecting the failures. Its results are descriptive. Neither path can certify sheet identity or prevent distant self-intersections."
)
end()
start(
    3,
    "Paired recovery experiments",
    "03   /   Masking measured coordinates on public TIFXYZ surfaces [3]",
)
p(
    "For each mask we hide all selected XYZ samples. We average distances to those samples within a gap and then give gaps equal weight. The baseline is the upstream routine pinned in baseline.sha256. Distances are in local voxels, which vary in physical size. Each result measures agreement with the published grid, including any errors already present in that grid."
)
head("3.1    Development and additional locations")
p(
    "Development used 96 transferred footprints and 93 square masks. Additional masks are rotated, perturbed ellipses in intact 20 × 20 windows. Centers differ by at least 20 steps along one axis among additional windows from a segment and by at least 13 from development centers on the same grid. The shape schedule cycles over three sizes. Candidate locations are enumerated with a deterministic seed. PHerc1447 uses a different segment, w058."
)
df = pd.read_csv("evidence/scores.csv", dtype={"segment": str})
b = df.iloc[189:]
rows = [["Additional segment", "Gaps", "Stock", "Earlier", "Revised", "Drop vs stock"]]
for k, d in list(b.groupby("segment")) + [("All", b)]:
    x = d.stock.mean()
    z = d.v2.mean()
    rows.append(
        [
            {
                "044": "0139 / 044",
                "045": "0139 / 045",
                "0306": "0306B",
                "w058": "1447 / w058",
            }.get(k, k),
            len(d),
            f"{x:.3f}",
            f"{d.v1.mean():.3f}",
            f"{z:.3f}",
            f"{100*(1-z/x):.1f}%",
        ]
    )
table(rows, [56, 203, 258, 328, 395, 463])
p(
    "Table 1. The seven papyri share acquisition and reconstruction conventions. Each segment improved on average. PHerc0306B improved by less than 20%. No independent-sample significance test is claimed.",
    1,
)
head("3.2    Tail error and selection effects")
p(
    "The median gap error fell from 2.216 to 0.557 voxels. Of 17,772 hidden points, the counts above four voxels were 5,290 for stock, 2,045 for the earlier patch and 1,815 for this revision. The worst point remained 233.56 voxels. Among 258 gaps accepted by Python, mean error was 1.044 versus 2.915 for stock on that same subset. Eleven refusals were excluded only from this last comparison."
)
end()
start(
    4,
    "What the scan can tell us",
    "04   /   Controlled intensity tests and naturally missing surfaces",
)
p(
    "In 84 of 96 development windows, registered uint8 CT blocks covered all methods. We sampled 17 positions along each estimated normal, at unit offsets from −8 to +8 on a one-eighth grid lattice. Mean absolute intensity difference to the intact sampling fell from 17.13 to 7.64, with wins on 75 windows. The earlier patch scored 8.44. Twelve PHerc1447 windows lacked complete data. This proxy measures intensity agreement, not ink or reading."
)
c.drawImage("evidence/natural.png", 48, y - 309, 497, 309)
y -= 318
p(
    "Figure 1. PHerc0009B, scan 20250521125136. Yellow overlays are estimated intersections on matched axial slices. Teal outlines gaps and orange shows low-intensity profiles. These three examples were selected for illustration. “Withheld” refers only to optional CT screening. Both C++ outputs fill all 35 gaps.",
    1,
)
head("One gap dominates the natural CT comparison")
p(
    "The two routines changed 3,098 coordinates across 33 gaps relative to one another. Among 198,632 profiles, 2,743 stock and 2,378 revised profiles had maximum intensity below 75 over offsets −4 to +4. Gap 28 explains 354 of the 365 fewer dark profiles. Its largest dark cluster nevertheless increased from 714 to 858 samples. The same seven gaps triggered the external threshold of 2% dark or 64 connected dark samples."
)
p(
    "No ground truth exists inside the natural holes. The accompanying review page offers five matched cuts per changed gap, with randomized labels. No human preference data are reported."
)
end()
start(
    5,
    "Reproducibility and limits",
    "05   /   Export checks, application scope and next test",
)
head("5.1    Tests on natural holes")
p(
    "The current OBJ file-export path was compiled with store operations disabled and compatible headers and libraries from release f7756c7. This test exercises --inpaint. It does not validate object-store mode, a complete current build, or the separate GUI button. At 100% retention, paired face lists matched exactly. At 25% on PHerc0211 and PHerc1447 there was no coordinate change, consistent with the restricted spacing range."
)
table(
    [
        ["Surface", "Vertices", "Faces", "Changed vertices"],
        ["PHerc0009B", "65,984", "129,396", "3,098"],
        ["PHerc0211", "22,424", "43,938", "6"],
        ["PHerc1447", "11,696", "22,516", "103"],
    ],
    [56, 210, 320, 423],
)
p(
    "Separately, the release flatboi processed prefilled PHerc0009B grids with 100% retention and ten symmetric Dirichlet iterations [4]. Energy rose from 8.001202 to 8.001225 and valid grid samples fell from 64,846 to 64,818. The area error rose from 0.007852 to 0.007928. The results do not demonstrate improved flattening."
)
head("5.2    Cost and comparisons")
p(
    "Median elapsed time for 189 windows in a single batch over three measured subprocess runs after warm-up was 1.845 s stock and 0.356 s revised. Separate Linux peak RSS observations were 10,092 and 10,448 KiB. The 126 ATLAS fine-grid outputs [5] matched stock byte for byte. This patch targets coarse grids. The earlier Koiter comparison [6] recorded no fills on 93 coarse square masks at its defaults, so no accuracy ranking is available."
)
p(
    "Before proposing a default change, repeat the comparison on untouched manuscripts and measure correction time and sheet continuity with independent reviewers. Preserve source meshes and all exclusion layers."
)
head("Sources and implementation records")
for s in [
    "[1] ScrollPrize/villa, Volume Cartographer. Baseline source adbc99aa. See baseline.sha256 and guard-v2.patch. github.com/ScrollPrize/villa",
    "[2] J. Duchon (1977). Splines minimizing rotation-invariant semi-norms in Sobolev spaces. Lecture Notes in Mathematics 571, 85–100. The discrete penalties here are empirical.",
    "[3] Vesuvius Challenge. CT Scans of Herculaneum Papyri. scrollprize.org/data. Figure adapted by Lucas Lavor. CC BY-NC 4.0 where applicable. See NOTICE.md.",
    "[4] M. Rabinovich et al. (2017). Scalable Locally Injective Mappings. ACM Trans. Graph. 36(2).",
    "[5] S. Lerognon. ATLAS-15k, huggingface.co/datasets/Qualzz20/ATLAS-15k.",
    "[6] kingsgold. ScrollPrize/villa pull request 3090. Comparator snapshot 2182494f.",
]:
    p(s, 1)
    y += 7
end()
start(
    6,
    "Controlled CT comparisons",
    "Appendix A   /   Measured reference, two fills and a difference map",
)
p(
    "Each group uses the same masked location. The first three views show the center sample of the 17-layer profile, with a shared display range within each group. The fourth image shows the mean change in absolute error over all layers. Positive differences favor the revised method. The comparison uses the intact grid as a sampling reference, not as a label for the true sheet."
)
c.drawImage("evidence/controlled.png", 48, y - 331, 497, 331)
y -= 347
p(
    "Figure 2. Within each segment the examples are sorted by reduction in CT error. The upper middle case is shown. The final group is the most adverse intensity change across all 84 windows. Each number after # identifies the transferred mask. Blank space outside the mask is excluded.",
    1,
)
head("How to interpret the last row")
p(
    "In the final comparison the geometry changes enough to raise the mean intensity error by 2.8 units. A smaller aggregate error cannot be assumed for every window. Physical voxel widths vary by scan, so neither intensity differences nor geometric errors should be interpreted as a universal measure of reading quality."
)
p(
    "The paired measurements, source identifiers and block hashes are supplied in evidence/ct.csv, assay/urls.json, holdout/urls.json and bench/blocks.sha256. No values were imputed for missing CT blocks.",
    1,
)
end()
c.save()

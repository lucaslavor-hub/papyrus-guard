"""Build the English technical note from paris4/ using ReportLab and Liberation."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor as C
from PIL import Image
from io import BytesIO
from reportlab.lib.utils import ImageReader

for name, face in [('R','Serif-Regular'),('S','Sans-Regular'),('B','Sans-Bold')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/liberation/Liberation'+face+'.ttf'))
c=Canvas('Paris4-Study.pdf',pagesize=(595,842),invariant=1)
c.setTitle('Reconstructing missing strips in PHercParis4')
c.setAuthor('Lucas Marinho de Lavor')
ink='#142F37'
green='#006C60'
def text(x,y,s,size=10,font='S',color=ink):
    assert pdfmetrics.stringWidth(s,font,size)<596-x,(s,x)
    c.setFillColor(C(color));c.setFont(font,size);c.drawString(x,y,s)
def page(n,topic,title):
    global y
    if n>1:
        print(n-1,y)
        assert y>32
        c.showPage()
    text(42,795,'PAPYRUS GUARD     /     '+topic,10,'B',green)
    text(430,795,'28 DECEMBER 2026',9)
    c.setStrokeColor(C('#a8c2be'));c.line(42,780,553,780)
    text(42,741,title,26,'R')
    text(42,25,'LUCAS LAVOR     /     TECHNICAL REPORT     •     PHercParis4',8,'B',green)
    text(520,25,str(n)+'   /   5',9)
    y=720
def para(s,small=False):
    global y
    p=Paragraph(s,ParagraphStyle('body',fontName='S' if small else 'R',fontSize=9.5 if small else 12,
                leading=13 if small else 16,textColor=C(ink)))
    _,h=p.wrap(510,750)
    y-=h;p.drawOn(c,42,y);y-=11
def head(s):
    global y
    y-=14;text(42,y,s,13,'B',green);y-=9
def table(rows,positions):
    global y
    for i,row in enumerate(rows):
        c.setFillColor(C(green if i==0 else '#e7f1ee' if i%2 else '#f4f6f5'))
        c.rect(42,y-23,511,23,fill=1,stroke=0)
        for j,(s,x) in enumerate(zip(row,positions)):
            assert pdfmetrics.stringWidth(s,'B',9.5)<(positions+[554])[j+1]-x-2,s
            text(x,y-15,s,9.5,'B' if not i else 'S','#ffffff' if not i else ink)
        y-=23
    y-=12
def figure(file,w):
    global y
    im=Image.open(file).convert('RGB')
    h=w*im.height/im.width
    buf=BytesIO();im.save(buf,format='JPEG',quality=88);buf.seek(0)
    y-=h;c.drawImage(ImageReader(buf),(595-w)/2,y,w,h);y-=9
page(1,'SURFACE REPAIR','Reconstructing missing strips in PHercParis4')
para('Lucas Marinho de Lavor  /  Independent research  /  December 2026  /  Technical report, preprint',True)
head('Abstract')
para('Forty-three recurring gaps in a June surface interrupt inspection of PHercParis4. We test whether legacy coordinates can be retained when a July release uses a different grid. Our first method estimates eight missing 3D vertices per row. Our second method transfers existing prediction pixels across registered surfaces. These operations have separate outputs and endpoints.')
para('On 94,067 paired July controls beyond the June depth range, mean position error decreased from 1.227 to 0.993 voxel relative to cubic Hermite interpolation. On 133 additional June controls the mean absolute CT sampling error decreased by 10.2%. In a separate experiment, preserving linear border connections while transferring map detail reduced intensity error by 39.3% over 1,704 wider tiles. The latter analysis is exploratory and uses model predictions as targets.')
head('Research question and scope')
para('The practical case is a researcher with existing June annotations. Where those coordinates are dispensable, an intact later surface may be preferable. Earlier Papyrus Guard work addressed small holes on coarse meshes with a curvature penalty. This study targets a recurring eight-node defect identified in Villa issue 2923 [1]. The two studies use different models and samples.')
head('What the evidence measures')
table([['Endpoint','Reference','Main limitation'],['Surface position','Withheld 3D coordinates','Real holes have no known target'],['CT sampling','Values at withheld positions','Same acquisition, nearby rows'],['Map continuity','Intact June predictions','Model errors may be shared'],['Classifier stability','Intact model distribution','No human transcription labels']],[51,187,360])
para('All measurements here concern one manuscript and scan. Repeated rows are spatially dependent. We report descriptive comparisons. No claim of newly read text, identification of physical fibers or a verified sheet crossing follows from these tests.')
head('Materials')
para('PHercParis4, scan 20260411134726 at 2.4 µm. Surface releases 20260623143441 and 20260701183126, w038–045. The project includes source hashes, per-column measurements, scripts and an offline reviewer [2, 3].',True)
page(2,'GEOMETRY','Estimating eight missing surface vertices')
para('For observed endpoints L and R, let C(j) = L + j(R − L)/9. We predict C(j) + the weighted sum of 48 observed residual vectors. Six rim columns per side and transverse differences at offsets 1, 2 and 4 describe local shape. A shared 48 × 8 matrix minimizes squared residual error plus the squared coefficient norm. No target vertex enters the features.')
para('Draw 80,000 candidate positions in June columns 0–4399 and retain intact neighborhoods. A second draw of 40,000 candidates supplies a 32-tree risk estimator for peak run error. Draws can overlap. Broad mode screens chord length, steps, reversals, extreme residuals and invalid coordinates. Selective mode also requires estimated peak error below one voxel.')
head('Paired position error in voxels')
table([['Withheld region','Runs','Hermite [1]','Guard','Nodes above 5, before / after'],['June +20','88,710','1.038','0.918','19,034 / 15,112'],['June −20','88,399','1.023','0.911','18,552 / 15,311'],['July outside June','94,067','1.227','0.993','29,348 / 18,152'],['July selective','33,331','0.568','0.442','661 / 139']],[51,178,245,323,383])
para('The first three rows use broad mode. Pairing requires both methods to accept the same positions. Of 96,165 eligible July runs, Hermite accepted 95,333 and broad Guard accepted 94,141. Selection changes the sample. Selective results cannot be compared directly to the broader means.')
head('Optional agreement with the July surface')
para('Project four observed rim points into July by local bilinear inversion. Bound the rim residuals, grid span and residual jump. Initialize eight projected points along the inner span. Require valid cells, positive column steps, offsets below 2.5 voxels and projected movement below one cell. Of 89,442 actual June runs, 39,406 passed selective mode and 17,591 also passed this check.')
table([['Same count at each offset','Retained','Mean error','Runs with peak above 2'],['Lowest risk','52,741','0.3504','1,960'],['Rim then risk','52,741','0.3678','1,880'],['Entire path','52,741','0.3509','1,210']],[51,232,311,396])
para('At offsets −20, +20 and +40, the path test retained different rows with fewer large misses. Mean error was slightly higher than risk ranking. The +40 control followed inspection of the first two offsets. Adjacent sheets can agree locally.',True)
page(3,'TOMOGRAPHY','Where the estimated surface samples the CT')
para('Shift each gap by 20 columns into known June geometry. For each of eight points sample 37 depths from −18 to +18 along a shared normal estimated from the observed rims. Trilinear interpolation gives 296 intensities per method per run. Average the absolute difference from sampling the intact coordinates.')
figure('evidence/ct_examples.png',475)
para('Figure 1. The 10th, 50th and 90th percentiles of per-run improvement. Each overlay uses the fourth point at the rounded reference depth. The left case illustrates two erroneous estimates. XY projection hides depth differences.',True)
table([['Sampling set','Hermite MAE','Guard MAE','Guard wins'],['43 center runs','7.532','6.958','31 / 43'],['Additional runs','7.743','6.953','94 / 133'],['Additional stripe means','7.785','7.084','26 / 38']],[51,226,340,444])
para('We reused 207 pinned blocks and searched up to 12 rows either side of the original centers. Complete interpolation support and a nonconstant reference were required. These controls are clustered around known locations. All 43 center results were reproduced.')
para('Among 176 measured runs, 47 passed selective mode and 11 also passed July verification. At equal counts per stripe, ranking by risk yielded MAE 3.836 versus 4.090 with verification. Our small CT subset provides no evidence of an advantage for the optional filter.',True)
page(4,'MAP TRANSFER','Testing continuity across a missing band')
para('Project June rims into July and sample the published downsampled model map. Strict selection checks observed flanks against local and shifted alternatives. In the −4,400 control, transfer on all eligible rows increased MAE from 11.05 to 13.14. On the 27,611 selected rows out of 156,717 it reduced MAE from 15.01 to 11.15. This strong selection limits coverage.')
head('Border connectivity')
para('Divide contiguous accepted rows into disjoint 16-row tiles, dropping short tails. Pixels above 128 form eight-connected components. Label each continuous bright run on the left and right borders by its first row. A link is a pair of opposite runs in the same component. Compare exact link sets with those of intact June predictions.')
para('On 1,356 tiles at −4,400, direct relay preserved 418 of 435 links and added two. Linear interpolation preserved all 435 and added six. We therefore tried a fallback. Keep registered July values only when their link set matches linear interpolation. Otherwise use linear values. Equality to linear connectivity at 128 is guaranteed by design. At other thresholds this guarantee disappears.')
head('Additional control at −3,200 mesh columns')
table([['Interior / method','Links matched','Extra','Missed','Intensity MAE'],['22 px / linear','562','25','1','16.093'],['22 px / transfer','529','12','34','11.218'],['22 px / fallback','562','25','1','11.522'],['26 px / linear','517','27','0','18.985'],['26 px / transfer','478','13','39','10.893'],['26 px / fallback','517','27','0','11.526']],[51,199,309,375,449])
para('Both widths use 1,704 tiles. We observed dark margins in the original gaps, then extended the donor coordinates two pixels on either side using the local UV step. We re-evaluated on the same locations. The wider result is exploratory. Its reference links differ because the observed borders moved. At 22 pixels and threshold 160, fallback missed 19 links while linear missed none.')
head('Classifier consistency is a separate endpoint')
para('Earlier 22-pixel transfer tests on 757 windows reduced mean total variation between predicted and intact letter distributions from 0.0896 to 0.0586. The top class matched 709 times versus 683 for linear, with 54 gains and 28 losses. Four disjoint selection orders retained the same direction. This classifier [4] was not evaluated on the wider fallback.',True)
page(5,'REVIEW AND REPRODUCTION','Reviewing real gaps without a known target')
para('Of 1,512 complete June tiles, both methods agreed on at least one connection in 231, disagreed in 25 and agreed on none in 1,256. Agreement is a review signal. Linear interpolation can connect unrelated marks and the two releases share a scan. The frame in the offline viewer locates each example in the original June map.')
for x,label in zip([46,171,299,422],['June gap','Linear','July transfer','Review choice']):
    text(x,y-10,label,10,'B',green)
y-=17
figure('relay/evidence/examples.png',501)
para('Figure 2. Top to bottom, agreement on a crossing, disagreement and no crossing. The third of six evenly spaced examples in each group is shown. Nearest-neighbor enlargement. The review choice in the middle row uses linear interpolation. Source imagery [2], derived views by Lucas Lavor, CC BY-NC 4.0 where applicable.',True)
head('Reproduction and practical limits')
para('Run villa_review.py on the exact June directory to write a separate TIFXYZ copy, change mask and decision log. Add the July option for stricter screening. The map workflow runs separately and produces review tiles with donor coordinates. Neither step writes to VC3D. Check sheet identity on CT before use. Next validation requires another manuscript and independent human assessment.')
head('Sources and code')
for label,url in [('1   Villa issue 2923 and pull request 3120, revision beae556a','https://github.com/ScrollPrize/villa/pull/3120'),('2   Vesuvius Challenge data, PHercParis4 sampling and model maps','https://scrollprize.org/data'),('3   Papyrus Guard methods, results, pinned inputs and review commands','https://github.com/lucaslavor-hub/papyrus-guard/tree/main/paris4'),('4   Chase Hendrick, Scrolls, letterclass-v1','https://github.com/ChaseHendrick/Scrolls')]:
    y-=16;text(42,y,label,10,'S',green);c.linkURL(url,(42,y-2,550,y+11))
print(5,y)
assert y>34
c.save()

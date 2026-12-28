"""Build review examples with the same ordering on every run."""
import csv
import io
import json
import base64
from pathlib import Path
import sys
from PIL import Image
from crossings import links, np


def uri(im):
    b = io.BytesIO()
    im.save(b, format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()


def main(folder):
    with (folder/'index.csv').open() as f:
        rows = list(csv.DictReader(f))
    tiles = np.load(folder/'tiles.npz')['images']
    groups = {'Agreement':[], 'Disagreement':[], 'No crossing':[]}
    for row, a in zip(rows, tiles):
        if row['choice']=='linear':
            group = 'Disagreement'
        elif links(a[2],128):
            group = 'Agreement'
        else:
            group = 'No crossing'
        groups[group].append((row,a))
    import cv2
    june = cv2.imread('20260623143441.jpg', 0)
    examples = []
    sheet = Image.new('L',(28*4,16*3))
    for j, (name, group) in enumerate(groups.items()):
        print(name, len(group))
        for k, index in enumerate(np.linspace(0,len(group)-1,6).round().astype(int)):
            row, a = group[index]
            ims = [Image.fromarray(np.ceil(img).astype('uint8')) for img in a]
            x, y = int(row['start']), int(row['row'])
            context = june[y-28:y+44,x-67:x+93].copy()
            assert context.shape == (72,160)
            examples.append(dict(context=uri(Image.fromarray(context)), group=name, x=row['start'], y=row['row'], choice=row['choice'],
                                 images=[uri(im) for im in ims]))
            if k==2:
                for pos,im in enumerate(ims):
                    sheet.paste(im,(pos*28,j*16))
    sheet.resize((1120,480), Image.Resampling.NEAREST).save('examples.png')
    root = Path(__file__).resolve().parent
    page = (root/'demo.tpl').read_text().replace('DATA_JSON',json.dumps(examples))
    for token, file in [('CT_IMAGE','ct_examples.png'), ('SURFACE_IMAGE','paris.png')]:
        im = Image.open(root.parent/'evidence'/file).convert('RGB')
        im.thumbnail((960,720))
        buf = io.BytesIO()
        im.save(buf,format='JPEG',quality=85)
        page = page.replace(token, 'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode())
    Path('Paris4-Review.html').write_text(page)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

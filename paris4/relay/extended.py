"""Match the wider, seam-aware review window on the additional control."""
import numpy as np
import cv2
import csv
from crossings import links, tiles, Image
from review_links import extend


def main():
    june = cv2.imread('20260623143441.jpg', 0)
    july = cv2.imread('20260701183126.jpg', 0)
    mesh = np.asarray(Image.open('20260623143441/x.tif'))
    d = np.load('map-3200.npz')
    uv = d['uv']
    lookup = {(c,t):i for i,(c,t) in enumerate(zip(d['x'], d['y']))}
    with open('extended.csv','w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['x','y','method','matched','extra','missed','mae'])
        for c, t, _ in tiles(-3200, june, mesh):
            truth = june[t:t+16,c-3:c+25]
            i = lookup[c,t]
            coords = extend(uv[i:i+16])
            if (coords < 0).any() or (coords >= np.array(july.shape[::-1])-1).any():
                raise ValueError('Outside map')
            relay = truth.copy()
            relay[:,1:-1] = cv2.remap(july, coords, None, cv2.INTER_LINEAR)
            u = np.arange(28)/27
            linear = truth[:,:1]*(1-u)+truth[:,-1:]*u
            choice = relay if links(relay,128)==links(linear,128) else linear
            ref = links(truth,128)
            for name, a in [('linear',linear),('relay',relay),('fallback',choice)]:
                pred = links(a,128)
                mae = np.abs(a.astype(float)-truth)[:,1:-1].mean()
                w.writerow([c-2,t,name,len(ref & pred),len(pred-ref),len(ref-pred),round(mae,6)])


if __name__ == '__main__':
    main()

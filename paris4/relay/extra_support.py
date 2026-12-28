import os
from relay import *
from confidence import support

a = cv2.imread("20260623143441.jpg", 0)
b = cv2.imread("20260701183126.jpg", 0)
for s in ((-3200,) if os.getenv("PG_EXTRA_CONTROL") == "1" else (0, 20, -20, 32, -32, -4400)):
    d = np.load(f"map{s}.npz")
    cert = np.concatenate(
        [support(f, p, ok)[ok] for _, _, f, p, _, ok, *_ in maps(s, a, b)]
    )
    np.save(f"support{s}", cert)

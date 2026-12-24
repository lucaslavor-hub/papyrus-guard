import numpy as np
from PIL import Image


def load(s):
    return np.stack([np.asarray(Image.open(f"{s}/{c}.tif")) for c in "xyz"], -1)

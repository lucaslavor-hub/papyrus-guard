from prototype_lines import (
    load_gray,
    phase_line_response,
    split_at_blanks,
    detect_tracks,
)
import numpy as np


def measure(img):
    pitch = 86
    resp, _ = phase_line_response(img, pitch, 0.25)
    tt = split_at_blanks(detect_tracks(resp, pitch, min_prom=3.0), img, pitch)
    t = [x for x in tt if x.length >= int(2.5 * pitch) and np.mean(x.proms) > 4]
    return len(t), sum(x.length for x in t) / pitch


if __name__ == "__main__":
    for file in ["20260623143441.jpg", "overlay.png", "strict-overlay.png"]:
        print(file, measure(load_gray(file, 4)), flush=True)

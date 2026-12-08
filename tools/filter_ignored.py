import csv
import sys
from collections import defaultdict

IOA_THRESHOLD = 0.5


def ioa(det, region):
    """Fraction of the detection's area that lies inside the region."""
    dx, dy, dw, dh = det
    rx, ry, rw, rh = region
    inter_w = max(0, min(dx + dw, rx + rw) - max(dx, rx))
    inter_h = max(0, min(dy + dh, ry + rh) - max(dy, ry))
    return inter_w * inter_h / (dw * dh)


def main():
    visdrone_txt, mot_in, mot_out = sys.argv[1:4]

    ignored = defaultdict(list)  # frame -> list of (x, y, w, h)
    with open(visdrone_txt) as f:
        for row in csv.reader(f):
            frame, _, x, y, w, h, _, category = (int(v) for v in row[:8])
            if category == 0:
                ignored[frame].append((x, y, w, h))

    kept, dropped = [], 0
    with open(mot_in) as f:
        for line in f:
            row = line.strip().split(',')
            frame = int(row[0])
            det = tuple(float(v) for v in row[2:6])
            if any(ioa(det, region) > IOA_THRESHOLD for region in ignored[frame]):
                dropped += 1
            else:
                kept.append(line)

    with open(mot_out, 'w') as f:
        f.writelines(kept)
    print(f'kept {len(kept)}, dropped {dropped} in ignored regions -> {mot_out}')


if __name__ == '__main__':
    main()
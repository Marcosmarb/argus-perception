import csv
import sys

visdrone_txt, out_txt = sys.argv[1:3]

PERSON_CATEGORIES = {1, 2}  # VisDrone: 1 pedestrian, 2 people

lines = []
with open(visdrone_txt) as f:
    for row in csv.reader(f):
        frame, track_id, x, y, w, h, score, category = (int(v) for v in row[:8])
        # YOUR PART: skip the row unless it is a person and score == 1
        if category not in PERSON_CATEGORIES or score != 1:
            continue
        lines.append((frame, track_id, x, y, w, h))

lines.sort()
with open(out_txt, 'w') as f:
    for frame, track_id, x, y, w, h in lines:
        f.write(f'{frame},{track_id},{x},{y},{w},{h},1,1,1\n')

print(f'{len(lines)} boxes, {len({l[1] for l in lines})} ids -> {out_txt}')
import csv
import sys

frames_csv, tracks_csv, out_txt = sys.argv[1:4]

stamp_to_frame = {}
with open(frames_csv) as f:
    for row in csv.DictReader(f):
        stamp_to_frame[row['stamp_ns']] = int(row['frame'])

lines = []
with open(tracks_csv) as f:
    for row in csv.DictReader(f):
        if row['class'] != 'person':
            continue
        frame = stamp_to_frame[row['stamp_ns']]
        x = float(row['cx']) - float(row['w']) / 2
        y = float(row['cy']) - float(row['h']) / 2
        w = float(row['w'])
        h = float(row['h'])
        conf = float(row['score'])
        lines.append((frame, int(row['id']), x, y, w, h, conf))

lines.sort()
with open(out_txt, 'w') as f:
    for frame, track_id, x, y, w, h, conf in lines:
        f.write(f'{frame},{track_id},{x:.2f},{y:.2f},{w:.2f},{h:.2f},{conf:.4f},-1,-1,-1\n')

print(f'{len(lines)} detections in {len({l[0] for l in lines})} frames -> {out_txt}')
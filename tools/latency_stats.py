import sys

import numpy as np

path = sys.argv[1]
skip = int(sys.argv[2]) if len(sys.argv) > 2 else 30
data = np.genfromtxt(path, delimiter=',', names=True)
lat = data['latency_ms'][skip:]
print(f'frames used: {len(lat)} (skipped first {skip} as warm-up)')
print(f'mean={lat.mean():.1f} ms  p50={np.percentile(lat, 50):.1f} ms  '
      f'p95={np.percentile(lat, 95):.1f} ms  p99={np.percentile(lat, 99):.1f} ms  '
      f'max={lat.max():.1f} ms')
#!/usr/bin/env bash
# Evaluate one or more recorded runs with TrackEval.
# Usage: tools/evaluate.sh <run_dir> [<run_dir> ...]
# Each run_dir must contain frames.csv and tracks.csv from one launch.
set -euo pipefail

SEQ=uav0000086_00000_v
REPO=$(cd "$(dirname "$0")/.." && pwd)
DATA=$REPO/data/VisDrone2019-MOT-val
ANN=$DATA/annotations/$SEQ.txt
EVAL=${EVAL_DIR:-$HOME/argus_eval}
TRACKEVAL=${TRACKEVAL_DIR:-$HOME/TrackEval}

# Ground truth (same for every run)
mkdir -p "$EVAL/gt/seqmaps" "$EVAL/gt/VisDrone-val/$SEQ/gt"
printf 'name\n%s\n' "$SEQ" > "$EVAL/gt/seqmaps/VisDrone-val.txt"
NUM_FRAMES=$(ls "$DATA/sequences/$SEQ"/*.jpg | wc -l)
printf '[Sequence]\nname=%s\nseqLength=%s\n' "$SEQ" "$NUM_FRAMES" \
    > "$EVAL/gt/VisDrone-val/$SEQ/seqinfo.ini"
python3 "$REPO/tools/visdrone_gt_to_mot.py" "$ANN" "$EVAL/gt/VisDrone-val/$SEQ/gt/gt.txt"

# One tracker folder per run
names=()
for run in "$@"; do
    name=$(basename "$run")
    out=$EVAL/trackers/VisDrone-val/$name/data
    mkdir -p "$out"
    python3 "$REPO/tools/tracks_to_mot.py" "$run/frames.csv" "$run/tracks.csv" "$run/mot.txt"
    python3 "$REPO/tools/filter_ignored.py" "$ANN" "$run/mot.txt" "$out/$SEQ.txt"
    names+=("$name")
done

cd "$TRACKEVAL"
python3 scripts/run_mot_challenge.py --BENCHMARK VisDrone --SPLIT_TO_EVAL val \
    --GT_FOLDER "$EVAL/gt" --TRACKERS_FOLDER "$EVAL/trackers" \
    --TRACKERS_TO_EVAL "${names[@]}" --METRICS HOTA CLEAR Identity \
    --USE_PARALLEL False --PRINT_CONFIG False --PLOT_CURVES False
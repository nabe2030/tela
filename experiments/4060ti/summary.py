"""Recompute headline numbers from checked JSONL with the Python standard library."""
import json
from pathlib import Path
from statistics import median
import sys

rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
runs = {row["label"]: row for row in rows}
assert len(rows) == len(runs) == 15
serial, concurrent = [], []
for i in range(5):
    a, b, pair = (runs[f"{i}-{tag}"] for tag in ("a", "b", "pair"))
    serial.append(a["wall"] + b["wall"])
    concurrent.append(pair["wall"])
    for d, one in enumerate((a, b)):
        twin = pair["devices"][str(d)]
        assert twin["seed"] == one["devices"][str(d)]["seed"] == 42 + 2*i + d
        assert twin["av_match"] == [True, True]
for mode in (False, True):
    clips = [x for row in rows if row["label"].endswith("pair") == mode
             for x in row["devices"].values()]
    assert len(clips) == 10
    assert all(x["rc"] == 0 and int(x["frames"]) == 56 and x["fps"] == "24/1"
               and x["channels"] == 2 and x["audio"] == "aac" for x in clips)
    print("Concurrent" if mode else "Sequential")
    for key in ("encode_ms", "sample_ms", "decode_ms"):
        print(key, median(float(x["stages"][key]) for x in clips))
s, p = median(serial), median(concurrent)
print(f"Two clips: {s:.3f} s sequential, {p:.3f} s concurrent")
print(f"{s/p:.2f}x throughput, {100*(1-p/s):.1f}% less time, 10 matching pairs")

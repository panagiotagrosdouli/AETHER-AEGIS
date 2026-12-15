"""Offline electrical-energy audit; local authorized AMOVFLY data only."""
import argparse
import csv
import hashlib
import io
import json
from math import isfinite
from pathlib import Path

REVISION = "67069ed00ddbebd62b71aa9bb1272415e9b15ff8"
FILES = {
    2: "ce4bc1da322fc86121c8439733290de3efd21fd7",
    4: "edbe2ebbd3c070bff2658ddd145b41eeba4e6952",
    6: "3b778138b22e35aaac3ed82bf30e1d126f91a1b1",
    8: "00ee6fb6482dab94ac93b0697e8046151e5aa9ea",
}


def integrate_csv(text):
    reader = csv.DictReader(io.StringIO(text))
    required = {"time", "battery_voltage", "battery_current"}
    if not reader.fieldnames or not required <= set(reader.fieldnames):
        raise ValueError("Missing required columns")
    previous = first = None
    energy = 0.
    count = duplicates = 0
    for row in reader:
        t, v, a = (float(row[k]) for k in ("time", "battery_voltage", "battery_current"))
        if not all(map(isfinite, (t, v, a))) or v <= 0 or a < 0:
            raise ValueError("Invalid measurement")
        power = v * a
        if previous is None:
            first = t
        else:
            dt = t - previous[0]
            if dt < 0:
                raise ValueError("Nonmonotonic timestamps")
            duplicates += int(dt == 0)
            energy += dt * (previous[1] + power) / 7200
        previous = (t, power)
        count += 1
    if count < 2 or previous[0] <= first:
        raise ValueError("Insufficient recording duration")
    duration = previous[0] - first
    return {"rows": count, "duration_s": duration, "energy_wh": energy,
            "mean_power_w": energy * 3600 / duration, "duplicate_timestamps": duplicates}


def evaluate(records):
    if set(records) != set(FILES):
        raise ValueError("Expected the four pinned speed settings")
    train = [records[s] for s in (2, 4, 6)]
    test = records[8]
    mean = sum(r["energy_wh"] for r in train) * 3600 / sum(r["duration_s"] for r in train)
    predicted = mean * test["duration_s"] / 3600
    actual = test["energy_wh"]
    return {"pooled_mean_power_w": mean, "predicted_wh": predicted, "actual_wh": actual,
            "absolute_error_wh": abs(predicted - actual),
            "relative_error_pct": 100 * (predicted - actual) / actual if actual > 0 else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Authorized local AMOVFLY checkout")
    args = parser.parse_args()
    records = {}
    for speed, expected in FILES.items():
        path = args.root / "FAFS" / "FAFS" / f"UavY_P0A10S{speed}_1.csv"
        raw = path.read_bytes()
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if blob != expected:
            raise ValueError(f"Pinned blob mismatch: {path.name}")
        records[speed] = {**integrate_csv(raw.decode("utf-8-sig")), "git_blob_sha1": blob}
    print(json.dumps({"revision": REVISION, "records": records, "baseline": evaluate(records)}, indent=2))


if __name__ == "__main__":
    main()

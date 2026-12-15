"""Reproduce D01 byte integrity and prepared-flight telemetry audit offline."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import median


def audit(raw, expected):
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    digest = hashlib.sha256(raw).hexdigest()
    if (len(raw), blob, digest) != (expected['bytes'], expected['git_blob_sha1'], expected['sha256']):
        raise ValueError('File byte count or hash mismatch')
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig')), strict=True)
    header = next(reader, [])
    names = ('time', 'battery_voltage', 'battery_current')
    if any(header.count(name) != 1 for name in names):
        raise ValueError('Missing or ambiguous required column')
    indices = [header.index(name) for name in names]
    first = previous = None
    gaps = []
    energy = 0.0
    rows = 0
    for row in reader:
        if len(row) != len(header):
            raise ValueError('Ragged CSV row')
        t, v, c = (float(row[i]) for i in indices)
        power = v * c
        if not all(map(math.isfinite, (t, v, c, power))) or v <= 0 or c < 0:
            raise ValueError('Invalid sample')
        if previous is None:
            first = t
        else:
            dt = t - previous[0]
            if not math.isfinite(dt) or dt <= 0:
                raise ValueError('Non-increasing or invalid timestamp')
            gaps.append(dt)
            energy += dt * (previous[1] + power) / 7200
        previous = (t, power)
        rows += 1
    if not gaps or not math.isfinite(energy):
        raise ValueError('Insufficient samples or invalid integral')
    med = median(gaps)
    return dict(bytes=len(raw), sha256=digest, git_blob_sha1=blob, rows=rows,
                duration_s=previous[0]-first, energy_wh=energy,
                median_interval_s=med, min_interval_s=min(gaps), max_interval_s=max(gaps),
                intervals_over_twice_median=sum(d > 2*med for d in gaps))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='Authorized AMOVFLY checkout at pinned revision')
    parser.add_argument('--manifest', type=Path, default=Path(__file__).resolve().parents[1] / 'evidence/amovfly_byte_audit_20261215.json')
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    results = []
    for record in manifest['records']:
        actual = audit((args.root / record['path']).read_bytes(), record)
        for key, value in actual.items():
            reference = record[key]
            if isinstance(value, float):
                match = math.isclose(value, reference, rel_tol=1e-10, abs_tol=1e-10)
            else:
                match = value == reference
            if not match:
                raise ValueError(f"Reproduction mismatch: {record['path']} {key}")
        results.append({'path': record['path'], **actual})
    print(json.dumps({'revision': manifest['revision'], 'records': results, 'manifest_match': True}, indent=2))


if __name__ == '__main__':
    main()

"""Versioned offline assessment records; no actuation or safety authorization."""
from dataclasses import dataclass, asdict
import json
from math import isfinite
import re

SHA = re.compile(r"[0-9a-f]{64}")


def number(value):
    return type(value) in (int, float) and isfinite(value)


@dataclass(frozen=True)
class Metadata:
    assessment_id: str
    source: str
    revision: str
    clock: str
    stamp_s: float
    valid_until_s: float
    frame: str
    calibration: str
    provenance_sha256: str
    valid: bool

    def validate(self, now_s, clock, frame):
        for value in (self.assessment_id, self.source, self.revision, self.clock, self.frame):
            if not isinstance(value, str) or not value.strip():
                raise ValueError("Missing metadata")
        if self.calibration not in {"unverified", "fitted", "heldout_evaluated"}:
            raise ValueError("Invalid calibration status")
        if not isinstance(self.provenance_sha256, str) or not SHA.fullmatch(self.provenance_sha256):
            raise ValueError("Invalid provenance hash")
        if not all(number(v) for v in (now_s, self.stamp_s, self.valid_until_s)):
            raise ValueError("Invalid time")
        if self.valid is not True or not self.stamp_s <= now_s <= self.valid_until_s:
            raise ValueError("Invalid, future or expired assessment")
        if self.clock != clock or self.frame != frame:
            raise ValueError("Clock/frame mismatch")


@dataclass(frozen=True)
class Assessment:
    metadata: Metadata
    kind: str
    value: float
    units: str
    semantics: str
    event: str | None = None
    destination: str | None = None
    route_sha256: str | None = None
    interval: tuple[float, float] | None = None
    interval_level: float | None = None

    def validate(self, now_s, clock, frame):
        self.metadata.validate(now_s, clock, frame)
        if not number(self.value):
            raise ValueError("Invalid estimate")
        optional = (self.event, self.destination, self.route_sha256, self.interval, self.interval_level)
        if self.kind == "pose_health":
            if (self.units != "1" or self.semantics != "diagnostic_score"
                    or not 0 <= self.value <= 1 or any(v is not None for v in optional)):
                raise ValueError("Invalid diagnostic score semantics")
        elif self.kind == "energy_remaining":
            if (self.units != "Wh" or self.semantics != "estimate" or self.value < 0
                    or any(v is not None for v in optional)):
                raise ValueError("Invalid energy estimate")
        elif self.kind == "recovery_probability":
            if (self.units != "1" or self.semantics != "model_conditional_probability"
                    or not isinstance(self.event, str) or not self.event.strip()
                    or not isinstance(self.destination, str) or not self.destination.strip()
                    or not isinstance(self.route_sha256, str) or not SHA.fullmatch(self.route_sha256)
                    or not isinstance(self.interval, (tuple, list)) or len(self.interval) != 2
                    or not all(number(v) for v in self.interval)
                    or not number(self.interval_level) or not 0 < self.interval_level < 1
                    or not 0 <= self.interval[0] <= self.value <= self.interval[1] <= 1):
                raise ValueError("Invalid model-conditional recovery assessment")
        else:
            raise ValueError("Unknown assessment kind")

    def to_json(self):
        return json.dumps({"schema_version": 1, **asdict(self)}, sort_keys=True, allow_nan=False)

    @classmethod
    def from_json(cls, raw):
        record = json.loads(raw)
        if type(record.get("schema_version")) is not int or record.pop("schema_version") != 1:
            raise ValueError("Unsupported schema")
        record["metadata"] = Metadata(**record["metadata"])
        if isinstance(record.get("interval"), list):
            record["interval"] = tuple(record["interval"])
        return cls(**record)


def replay(lines, *, now_s, clock, frame):
    """Validate external JSONL records; report all rejections, never issue commands."""
    accepted, rejected, seen = [], [], set()
    for index, line in enumerate(lines, 1):
        try:
            record = Assessment.from_json(line)
            record.validate(now_s, clock, frame)
            key = record.metadata.assessment_id
            if key in seen:
                raise ValueError("Duplicate assessment ID")
            seen.add(key)
            accepted.append(record)
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
            rejected.append({"line": index, "reason": str(exc)})
    return accepted, rejected

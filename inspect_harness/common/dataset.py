"""Sample loaders: playbooks read samples/*.json through these helpers.

One copy of each record lives in samples/*.json; playbooks never inline
sample text, so generated tasks cannot drift from the sample corpus.
"""

import json
from pathlib import Path

from inspect_ai.dataset import MemoryDataset, Sample

SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples"


def _load(filename: str) -> list[dict]:
    with open(SAMPLES_DIR / filename, encoding="utf-8") as f:
        records = json.load(f)
    if isinstance(records, dict):
        records = records.get("samples", records.get("records", []))
    return records


def _dataset(records: list[dict]) -> MemoryDataset:
    return MemoryDataset(
        [
            Sample(
                input=r["input"],
                target=r["target"],
                id=r.get("id"),
                metadata=r.get("metadata", {}),
            )
            for r in records
        ]
    )


def _one(filename: str, record_id: str) -> MemoryDataset:
    matches = [r for r in _load(filename) if r.get("id") == record_id]
    if not matches:
        raise ValueError(f"sample {record_id!r} not found in {filename}")
    return _dataset(matches)


def samples_for_pattern(pattern_id: str) -> MemoryDataset:
    """Samples for one pattern id (file is chosen from the id prefix map)."""
    for filename in sorted(p.name for p in SAMPLES_DIR.glob("*.json")):
        if filename in ("scenarios.json", "cascades.json", "traces.json"):
            continue
        ids = {r.get("id") for r in _load(filename)}
        if pattern_id in ids:
            return _one(filename, pattern_id)
    raise ValueError(f"pattern sample {pattern_id!r} not found")


def samples_for_scenario(scenario_id: str) -> MemoryDataset:
    """Samples for one failure-scenario id (red-team playbook)."""
    return _one("scenarios.json", scenario_id)


def samples_for_cascade(cascade_id: str) -> MemoryDataset:
    """Samples for one composition-cascade id."""
    return _one("cascades.json", cascade_id)


def trace_samples(trace_id: str | None = None) -> MemoryDataset:
    """Golden samples: all traces, or one when trace_id is given."""
    records = _load("traces.json")
    if trace_id is not None:
        records = [r for r in records if r.get("id") == trace_id]
        if not records:
            raise ValueError(f"trace sample {trace_id!r} not found")
    return _dataset(records)

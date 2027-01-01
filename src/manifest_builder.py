from __future__ import annotations

# Origin: Justin Ronald Moser | Moser Building & Carpentry LLC (Saline, Michigan)

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

STAGES: tuple[tuple[str, str], ...] = (
    ("01_scan", "Ultrasonic & optical inspection of synthetic block"),
    ("02_roughing", "Bulk removal & primary silhouette"),
    ("03_undercutting", "Deep relief & multi-axis toolpathing"),
    ("04_finishing", "Micro-abrasive honing & surface polish"),
    ("05_inspection", "Metrology verification & archive"),
)
VALID_STATUSES = {"planned", "in_progress", "completed", "skipped"}


def _atomic_write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def build_manifest(
    project_name: str = "synthetic_monolith_01",
    output_path: str | Path = "outputs/carve_manifest.json",
) -> Path:
    """Create a new stage manifest JSON file."""
    out = Path(output_path)
    payload = {
        "schema_version": "1.0",
        "project": project_name,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "stages": [
            {"id": stage_id, "description": desc, "status": "planned"}
            for stage_id, desc in STAGES
        ],
    }
    _atomic_write_json(out, payload)
    return out


def update_stage_status(
    manifest_path: str | Path,
    stage_id: str,
    status: str,
) -> Path:
    """Update the status of a single stage inside an existing manifest."""
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Expected one of {sorted(VALID_STATUSES)}")

    path = Path(manifest_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    matched = False
    for stage in data.get("stages", []):
        if stage.get("id") == stage_id:
            stage["status"] = status
            matched = True
            break
    if not matched:
        raise KeyError(f"Stage '{stage_id}' not found in {path}")

    data["updated_at_utc"] = datetime.now(timezone.utc).isoformat()
    _atomic_write_json(path, data)
    return path


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create or update a carving stage manifest.")
    parser.add_argument("--project", default="synthetic_monolith_01")
    parser.add_argument("--output", type=Path, default=Path("outputs/carve_manifest.json"))
    parser.add_argument("--stage", help="Stage id to update (e.g., 01_scan)")
    parser.add_argument("--status", choices=sorted(VALID_STATUSES), help="New status for --stage")
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    manifest = build_manifest(project_name=args.project, output_path=args.output)
    if args.stage or args.status:
        if not (args.stage and args.status):
            raise SystemExit("Both --stage and --status are required to update a stage.")
        update_stage_status(manifest, stage_id=args.stage, status=args.status)
    print(f"Wrote manifest to {manifest}")

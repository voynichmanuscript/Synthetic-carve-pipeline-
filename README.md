# Synthetic Carve Pipeline

Procedural Python pipeline for synthetic-block carving workflows—SDF mesh export (`.stl`/`.obj`), atomic stage manifests, 4x4 contact sheets, unit tests, and CI.

Author: Justin Ronald Moser — Moser Building & Carpentry LLC (Saline, Michigan)

## Modules

- `src/sdf_carver.py`: Generates a fluted, undercut monolith signed-distance-like field, extracts a surface via marching cubes, repairs winding if needed, and exports `.stl` / `.obj`.
- `src/manifest_builder.py`: Creates and updates JSON fabrication/inspection manifests (`01_scan` through `05_inspection`) using atomic writes.
- `src/grid_generator.py`: Packs up to 16 rendered frames into a labeled 4x4 contact sheet.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.sdf_carver --grid-size 128 --output outputs/synthetic_carve.stl
python -m src.manifest_builder --project synthetic_monolith_01
python -m src.grid_generator --inputs renders/*.png --output outputs/carving_grid_4x4.jpg

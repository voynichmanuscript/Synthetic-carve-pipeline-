from __future__ import annotations

# Origin: Justin Ronald Moser | Moser Building & Carpentry LLC (Saline, Michigan)

import argparse
from pathlib import Path
import numpy as np
from skimage.measure import marching_cubes
import trimesh


def carved_monolith_sdf(grid_size: int = 128) -> np.ndarray:
    """Create a signed-distance-like field for a fluted, undercut synthetic block."""
    if grid_size < 16:
        raise ValueError("grid_size must be at least 16")

    lin = np.linspace(-1.0, 1.0, grid_size)
    x, y, z = np.meshgrid(lin, lin, lin, indexing="ij")

    block = np.maximum.reduce([np.abs(x) - 0.72, np.abs(y) - 0.55, np.abs(z) - 0.85])
    taper = 0.18 * np.clip((z + 0.85) / 1.7, 0.0, 1.0)
    block = block + taper * 0.35

    angle = np.arctan2(y, x)
    radius = np.sqrt(x**2 + y**2)
    flutes = 0.045 * np.cos(18.0 * angle + 2.5 * z) * np.exp(-((radius - 0.55) ** 2) / 0.08)

    core = np.sqrt(x**2 + y**2 + (0.65 * z) ** 2) - 0.58
    field = np.minimum(block + flutes, core + 0.12 * np.sin(10.0 * z))

    # Ensure a closed surface exists inside the volume for marching cubes.
    field = field.copy()
    field[[0, -1], :, :] = 1.0
    field[:, [0, -1], :] = 1.0
    field[:, :, [0, -1]] = 1.0
    return field


def export_carving_mesh(
    output_path: str | Path = "outputs/synthetic_carve.stl",
    grid_size: int = 128,
) -> Path:
    """Extract a mesh from the carving SDF and export it as STL or OBJ."""
    field = carved_monolith_sdf(grid_size=grid_size)
    verts, faces, normals, _ = marching_cubes(
        field,
        level=0.0,
        spacing=(2.0 / grid_size,) * 3,
    )

    mesh = trimesh.Trimesh(vertices=verts, faces=faces, vertex_normals=normals, process=True)
    if not mesh.is_winding_consistent:
        mesh.fix_normals()

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(out)
    return out


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export a synthetic carved monolith mesh.")
    parser.add_argument("--grid-size", type=int, default=128, help="Voxel grid resolution (>= 16)")
    parser.add_argument("--output", type=Path, default=Path("outputs/synthetic_carve.stl"))
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    exported = export_carving_mesh(output_path=args.output, grid_size=args.grid_size)
    print(f"Exported carved mesh to {exported}")

from __future__ import annotations

# Origin: Justin Ronald Moser | Moser Building & Carpentry LLC (Saline, Michigan)

import argparse
from pathlib import Path
from PIL import Image, ImageDraw


def make_contact_sheet(
    image_paths: list[Path],
    output_path: str | Path = "outputs/carving_grid_4x4.jpg",
    tile_size: tuple[int, int] = (512, 512),
    cols: int = 4,
    rows: int = 4,
    strict: bool = False,
) -> Path:
    """Assemble up to cols*rows images into a labeled contact sheet."""
    if cols < 1 or rows < 1:
        raise ValueError("cols and rows must be >= 1")

    sheet = Image.new("RGB", (cols * tile_size[0], rows * tile_size[1]), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)

    capacity = cols * rows
    placed = 0
    for path in image_paths:
        if placed >= capacity:
            break
        src = Path(path)
        if not src.exists():
            if strict:
                raise FileNotFoundError(f"Missing input image: {src}")
            continue

        r, c = divmod(placed, cols)
        x0, y0 = c * tile_size[0], r * tile_size[1]
        with Image.open(src) as img:
            fitted = img.convert("RGB").resize(tile_size, Image.Resampling.LANCZOS)
            sheet.paste(fitted, (x0, y0))
        draw.rectangle([x0 + 8, y0 + 8, x0 + 58, y0 + 34], fill=(0, 0, 0))
        draw.text((x0 + 16, y0 + 14), f"{placed + 1:02d}", fill=(255, 255, 255))
        placed += 1

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=92)
    return out


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a 4x4 contact sheet from images.")
    parser.add_argument("--inputs", nargs="+", type=Path, required=True, help="Input image paths")
    parser.add_argument("--output", type=Path, default=Path("outputs/carving_grid_4x4.jpg"))
    parser.add_argument("--cols", type=int, default=4)
    parser.add_argument("--rows", type=int, default=4)
    parser.add_argument("--strict", action="store_true", help="Fail if any input image is missing")
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    out = make_contact_sheet(
        image_paths=args.inputs,
        output_path=args.output,
        cols=args.cols,
        rows=args.rows,
        strict=args.strict,
    )
    print(f"Wrote contact sheet to {out}")

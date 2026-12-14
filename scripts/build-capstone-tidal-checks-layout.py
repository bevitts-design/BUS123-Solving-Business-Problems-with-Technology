"""Generate the student-facing Tidal Goods Checks layout from public labels only."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "CAPSTONE/M03/assets/bus123-capstone-m03-l01-option-a-checks-layout.png"
)
SCALE = 2
LEFT = 36
TOP = 24
WIDTHS = (158, 143, 137, 185, 91, 79)
STEEL = "#355773"
INK = "#1a1f2c"
GRID = "#cad7d0"
SAGE = "#eaf3ec"

BANDS = {
    1: "Checks",
    3: "Duplicate log",
    8: "Source reconciliation",
    15: "Spot-check",
    19: "Demand test",
    25: "PivotTable checks",
    26: "Lean order · Accessories",
    31: "Both orders · Cash committed",
}
HEADERS = {
    4: ("Order-line ID", "Extra copies\nexcluded"),
    9: ("Measure", "Original export", "Cleaned table", "Notes"),
    16: ("Order quantity", "Unit cost", "My calculation", "Model result", "Difference"),
    20: ("Run", "Demand", "Predicted sales", "Observed sales"),
    27: ("SUMIFS total", "COUNTIFS rows", "PivotTable 1 total", "Difference"),
    32: ("Order", "Sum from\nPivotTable 1", "Summary total", "Difference"),
}
# Each tuple gives the first and last row, column count, and optional row labels.
RESPONSE_AREAS = [
    (5, 6, 2, ()),
    (10, 13, 4, ("Order-line IDs", "Numeric quantities", "Unmatched SKUs", "Row reconciliation")),
    (17, 17, 5, ()),
    (21, 23, 4, ("Original", "Test", "Restored")),
    (28, 28, 4, ()),
    (33, 34, 4, ("Lean order", "Bulk order")),
]


def font(size, bold=False):
    name = "Arial Bold.ttf" if bold else "Arial.ttf"
    try:
        return ImageFont.truetype(f"/System/Library/Fonts/Supplemental/{name}", size * SCALE)
    except OSError:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(name, size * SCALE)


def scaled(*points):
    return tuple(point * SCALE for point in points)


def main():
    response_rows = {
        row: (columns, labels[row - first] if labels else "")
        for first, last, columns, labels in RESPONSE_AREAS
        for row in range(first, last + 1)
    }
    heights = {row: 14 for row in range(1, 35)}
    heights.update(dict.fromkeys(BANDS, 26))
    heights.update(dict.fromkeys(HEADERS, 28))
    heights.update(dict.fromkeys(response_rows, 24))
    heights.update({1: 36, 4: 40, 32: 40})
    right = LEFT + sum(WIDTHS)
    canvas = Image.new("RGB", scaled(right + 8, TOP + sum(heights.values()) + 8), "white")
    draw = ImageDraw.Draw(canvas)
    body_font = font(14)
    heading_font = font(14, bold=True)
    band_font = font(17, bold=True)
    coordinate_font = font(12)

    def cell(x, y, width, height, label="", fill="white", color=INK,
             face=body_font, border=GRID, centered=False):
        draw.rectangle(scaled(x, y, x + width, y + height), fill=fill, outline=border)
        if label:
            text_x = x + width / 2 if centered else x + 7
            draw.multiline_text(
                scaled(text_x, y + height / 2), label, fill=color, font=face,
                anchor="mm" if centered else "lm", spacing=0,
            )

    cell(0, 0, LEFT, TOP, fill="#f0f3f2")
    x = LEFT
    for index, width in enumerate(WIDTHS):
        cell(x, 0, width, TOP, chr(ord("A") + index), "#f0f3f2",
             STEEL, coordinate_font, centered=True)
        x += width

    y = TOP
    for row, height in heights.items():
        cell(0, y, LEFT, height, str(row), "#f0f3f2", STEEL, coordinate_font, centered=True)
        if row in BANDS:
            fill = STEEL if row == 1 else "white" if row in (26, 31) else SAGE
            color = "white" if row == 1 else STEEL
            cell(LEFT, y, right - LEFT, height, BANDS[row], fill, color,
                 font(24, bold=True) if row == 1 else band_font, border=fill)
        if row in HEADERS:
            x = LEFT
            for width, label in zip(WIDTHS, HEADERS[row]):
                cell(x, y, width, height, label, STEEL, "white", heading_font, border="#57728a")
                x += width
        if row in response_rows:
            columns, row_label = response_rows[row]
            x = LEFT
            for index, width in enumerate(WIDTHS[:columns]):
                label = row_label if index == 0 else ""
                cell(x, y, width, height, label, "white" if label else "#f8fbf9")
                x += width
        y += height

    canvas.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()

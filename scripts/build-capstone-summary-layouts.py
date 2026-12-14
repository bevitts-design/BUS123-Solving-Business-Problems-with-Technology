"""Generate the blank Capstone 3 Summary PNGs with Pillow."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parents[1] / "CAPSTONE/M03/assets"
FONT_DIR = Path("/System/Library/Fonts/Supplemental")
SCALE = 2
WIDTH = 620
LEFT = 16
RIGHT = 604
COLUMNS = (LEFT, 316, 460, RIGHT)
NAVY = "#355773"
INK = "#1a1f2c"
WASH = "#eaf3ec"
GRID = "#c4d0ce"
BLANK = "#f8fbf9"
STATISTICS = ("Mean", "Median", "Mode", "Standard deviation")


def font(size, bold=False):
    filename = "Arial Bold.ttf" if bold else "Arial.ttf"
    try:
        return ImageFont.truetype(str(FONT_DIR / filename), size * SCALE)
    except OSError:
        fallback = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(fallback, size * SCALE)


def scaled(points):
    return tuple(point * SCALE for point in points)


def render(option, decisions, sections, *, statistics_note=""):
    note_height = 22 if statistics_note else 0
    height = 91 + sum(26 * bool(title) + 28 * len(rows) + 12 for title, rows in sections)
    height += note_height
    image = Image.new("RGB", scaled((WIDTH, height)), "white")
    draw = ImageDraw.Draw(image)

    def text(value, x, y, size, color=INK, bold=False):
        draw.text(scaled((x, y)), value, font=font(size, bold), fill=color, anchor="lm")

    text("Summary", LEFT, 29, 28, NAVY, True)
    y = 57
    draw.rectangle(scaled((LEFT, y, RIGHT, y + 30)), fill=NAVY)
    for x, label in zip(COLUMNS, ("Measure", *decisions)):
        text(label, x + 9, y + 15, 15, "white", True)
    y += 30

    for title, rows in sections:
        if title:
            note = statistics_note if rows == STATISTICS else ""
            band_height = 26 + (note_height if note else 0)
            draw.rectangle(scaled((LEFT, y, RIGHT, y + band_height)), fill=WASH)
            text(title, LEFT + 9, y + 13, 16, NAVY, True)
            if note:
                text(note, LEFT + 9, y + 35, 14, NAVY)
            y += band_height
        top = y
        bottom = top + 28 * len(rows)
        draw.rectangle(scaled((COLUMNS[1], top, RIGHT, bottom)), fill=BLANK)
        for label in rows:
            text(label, LEFT + 9, y + 14, 15)
            y += 28
            draw.line(scaled((LEFT, y, RIGHT, y)), fill=GRID, width=SCALE)
        for x in COLUMNS:
            draw.line(scaled((x, top, x, bottom)), fill=GRID, width=SCALE)
        y += 12

    path = OUTPUT / f"bus123-capstone-m03-l01-option-{option}-summary-layout.png"
    image.save(path, optimize=True)
    print(f"{path.name} {image.width} × {image.height}")


def main():
    demand = (
        "Revenue", "Gross profit", "Ending inventory at cost", "Unmet units",
        "Gross margin", "Products with unmet demand",
    )
    cash = (
        "Month 12 cash", "Month-ends below the floor", "Minimum cash balance",
        "Average monthly net cash flow",
    )
    render("a", ("Lean order", "Bulk order"), (
        ("", ("Cash committed", "Budget headroom")),
        ("Normal demand", demand),
        ("Downside demand", demand),
        ("Descriptive Statistics for Normal-Demand Unmet Units", STATISTICS),
    ), statistics_note="For each order, use one value per product. Include zero unmet units.")
    render("b", ("Pay cash", "Partial loan"), (
        ("", ("Purchase-day cash", "Monthly payment", "Total interest")),
        ("Base", cash),
        ("Downside", (*cash[:3], "Cash-floor headroom", cash[3])),
        ("Descriptive Statistics", STATISTICS),
    ))
    render("c", ("Growth mix", "Balanced mix"), (
        ("", (
            "Total allocation", "Base return ($)", "Base return (%)", "Downside return ($)",
            "Downside return (%)", "Largest asset-class weight", "Concentration headroom",
            "Downside headroom",
        )),
        ("Asset-class weights", ("Equity", "Fixed income", "Cash and short term")),
        ("Descriptive Statistics", STATISTICS),
    ))


if __name__ == "__main__":
    main()

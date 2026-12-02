"""Generate the blank Harborside Cash Model layout for the student handout."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "CAPSTONE/M03/assets/bus123-capstone-m03-l01-option-b-cash-model-layout.png"
)
SCALE = 2
LEFT = 16
INK = "#1a1f2c"
STEEL = "#355773"
GRID = "#c4d0ce"
BLANK = "#f8fbf9"


def font(size, bold=False):
    family = "Arial Bold.ttf" if bold else "Arial.ttf"
    try:
        return ImageFont.truetype(f"/System/Library/Fonts/Supplemental/{family}", size * SCALE)
    except OSError:
        family = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(family, size * SCALE)


def scaled(*points):
    return tuple(point * SCALE for point in points)


def draw_table(draw, top, widths, headers, rows, header_height=26):
    x = LEFT
    for width, heading, values in zip(widths, headers, zip(*rows), strict=True):
        draw.rectangle(
            scaled(x, top, x + width, top + header_height), fill=STEEL, outline="#57728a"
        )
        draw.multiline_text(
            scaled(x + 7, top + 5), heading, font=font(13, bold=True), fill="white", spacing=0
        )
        y = top + header_height
        for value in values:
            draw.rectangle(
                scaled(x, y, x + width, y + 24), fill="white" if value else BLANK, outline=GRID
            )
            draw.text(scaled(x + 7, y + 12), value, font=font(13), fill=INK, anchor="lm")
            y += 24
        x += width


def main():
    image = Image.new("RGB", scaled(840, 448), "white")
    draw = ImageDraw.Draw(image)
    draw.text(scaled(LEFT, 10), "Cash Model", font=font(25, bold=True), fill=STEEL)
    draw.text(scaled(LEFT, 48), "Financing inputs", font=font(17, bold=True), fill=STEEL)
    draw_table(
        draw,
        73,
        (230, 120, 120),
        ("Measure", "Pay cash", "Partial loan"),
        tuple((label, "", "") for label in (
            "Opening cash",
            "MRI price",
            "Loan proceeds",
            "Purchase-day cash",
            "Monthly payment",
            "Cash floor met on purchase day?",
        )),
    )

    draw.text(scaled(LEFT, 256), "HarborsideModel", font=font(17, bold=True), fill=STEEL)
    draw_table(
        draw,
        282,
        (87, 56, 55, 77, 91, 94, 86, 93, 79, 90),
        (
            "Financing\noption", "Month\nID", "Quarter", "Operating\ncash",
            "Base\nmonthly cash\nchange", "Downside\nmonthly cash\nchange", "Base\nending cash\nbalance",
            "Downside\nending cash\nbalance", "Base below\nfloor", "Downside\nbelow floor",
        ),
        tuple(
            (option, month, "Q1", *("",) * 7)
            for option in ("Pay cash", "Partial loan")
            for month in ("M01", "M02")
        ),
        header_height=49,
    )
    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()

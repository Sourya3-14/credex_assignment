import io
from PIL import Image, ImageDraw, ImageFont

from app.models.schemas import PublicReportResponse

WIDTH = 1200
HEIGHT = 630


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def render_og_image(report: PublicReportResponse) -> bytes:
    """Render a 1200x630 Open Graph PNG card showing the report's savings figure."""
    calc = report.calculation
    img = Image.new("RGB", (WIDTH, HEIGHT), color=(15, 23, 42))  # #0f172a
    draw = ImageDraw.Draw(img)

    # Accent top bar
    draw.rectangle([(0, 0), (WIDTH, 12)], fill=(20, 184, 166))  # #14b8a6

    # Card container
    draw.rounded_rectangle(
        [(56, 56), (WIDTH - 56, HEIGHT - 56)],
        radius=24,
        fill=(30, 41, 59),  # #1e293b
        outline=(51, 65, 85),
        width=2,
    )

    font_tag = _load_font(26)
    font_hero = _load_font(76)
    font_sub = _load_font(36)
    font_meta = _load_font(28)

    draw.text((104, 96), "METERLINE LLM COST OPTIMIZER", fill=(45, 212, 191), font=font_tag)

    if calc.savings_tier == "already_efficient":
        headline = "Already Efficient Setup"
        subline = f"Current spend: ${calc.current_monthly_spend:,.0f}/mo (under $50/mo in extra savings)"
    else:
        headline = f"Save ${calc.monthly_savings:,.0f}/mo"
        subline = f"${calc.annual_savings:,.0f}/year in potential LLM API savings"

    draw.text((104, 170), headline, fill=(248, 250, 252), font=font_hero)
    draw.text((104, 275), subline, fill=(203, 213, 225), font=font_sub)

    # Spend comparison row
    draw.text(
        (104, 385),
        f"Current: ${calc.current_monthly_spend:,.0f}/mo   ->   Optimized: ${calc.optimized_monthly_spend:,.0f}/mo",
        fill=(148, 163, 184),
        font=font_meta,
    )

    if calc.lines:
        top_line = calc.lines[0]
        draw.text(
            (104, 455),
            f"Top switch: {top_line.current_model} -> {top_line.recommended_model}",
            fill=(94, 234, 212),
            font=font_meta,
        )

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

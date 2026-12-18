#!/usr/bin/env python3
"""Refresh the profile README's Composer of the Month poster."""

from __future__ import annotations

import argparse
import html
import math
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

START_MARKER = "<!-- COMPOSER_OF_THE_MONTH:START -->"
END_MARKER = "<!-- COMPOSER_OF_THE_MONTH:END -->"
POSTER_RELATIVE_PATH = Path("assets/composer-of-the-month.svg")

# Each month has a distinct palette and illustration motif. Calendar copy is
# intentionally kept verbatim from the approved README calendar.
SELECTIONS = {
    1: {
        "month": "January",
        "selection": "Philip Glass",
        "celebration": "90th birthday",
        "theme": "repeating-glass",
        "palette": ("#101820", "#F5F2E9", "#69D6C5", "#F2B84B", "#263642"),
    },
    2: {
        "month": "February",
        "selection": "John Adams",
        "celebration": "80th birthday",
        "theme": "minimalist-pulse",
        "palette": ("#19213B", "#F7F1E8", "#FF6B6B", "#F4C95D", "#2B3658"),
    },
    3: {
        "month": "March",
        "selection": "Beethoven",
        "celebration": "200th death anniversary",
        "theme": "dramatic-burst",
        "palette": ("#331D2C", "#FFF4E6", "#F26B5B", "#FFC857", "#553348"),
    },
    4: {
        "month": "April",
        "selection": "Bach — St Matthew Passion",
        "celebration": "300th premiere anniversary",
        "theme": "engraved-score",
        "palette": ("#143A3B", "#F7F3E8", "#D7B56D", "#76C7B7", "#245253"),
    },
    5: {
        "month": "May",
        "selection": "Stravinsky — Oedipus Rex",
        "celebration": "100th anniversary of its first performance",
        "theme": "cubist-stage",
        "palette": ("#29223B", "#F9F1E6", "#F46D5E", "#A9D18E", "#41365A"),
    },
    6: {
        "month": "June",
        "selection": "Yugo Kanno",
        "celebration": "50th birthday (5 June 1977)",
        "theme": "sound-wave",
        "palette": ("#0B2638", "#F0F6F5", "#47D7C8", "#F3A712", "#17445A"),
    },
    7: {
        "month": "July",
        "selection": "Ernő Dohnányi",
        "celebration": "150th birthday",
        "theme": "summer-bloom",
        "palette": ("#382416", "#FFF5E1", "#F08A5D", "#F9D56E", "#573820"),
    },
    8: {
        "month": "August",
        "selection": "Josef Strauss",
        "celebration": "200th birthday",
        "theme": "waltz-spiral",
        "palette": ("#223225", "#F7F4E9", "#A8C686", "#E6B566", "#384D3B"),
    },
    9: {
        "month": "September",
        "selection": "Maria Callas",
        "celebration": "50th death anniversary (16 September 1977)",
        "theme": "opera-spotlight",
        "palette": ("#301B31", "#FFF4EA", "#E79A9A", "#D9B56D", "#4B2B4D"),
    },
    10: {
        "month": "October",
        "selection": "Schubert — Winterreise",
        "celebration": "200th anniversary of composition",
        "theme": "winter-journey",
        "palette": ("#1B2D3C", "#F2F4F5", "#9CC7D8", "#D8B978", "#2A4558"),
    },
    11: {
        "month": "November",
        "selection": "Barbara Strozzi",
        "celebration": "350th death anniversary",
        "theme": "baroque-ornament",
        "palette": ("#402418", "#FFF2DF", "#D8955A", "#D6B66D", "#5A3524"),
    },
    12: {
        "month": "December",
        "selection": "Brahms — Symphony No. 2",
        "celebration": "150th premiere anniversary",
        "theme": "symphonic-rings",
        "palette": ("#1C2540", "#F5F0E7", "#9AC5A2", "#E3B66A", "#303D61"),
    },
}


def parse_date(value: str | None) -> date:
    if value is None:
        selected_date = datetime.now(timezone.utc).date()
    else:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError("date must use YYYY-MM-DD format")
        try:
            selected_date = date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f"invalid date: {value}") from exc
    if selected_date.year != 2027:
        raise ValueError("date must be within 2027")
    return selected_date


def motif_art(theme: str, accent: str, secondary: str, highlight: str) -> str:
    """Return decorative, self-contained SVG shapes for a month's theme."""
    if theme == "repeating-glass":
        shapes = "".join(
            f'<rect x="{760 + i * 32}" y="{115 + (i % 3) * 28}" width="18" height="{300 - (i % 3) * 35}" rx="9" fill="{accent}" opacity=".72"/>'
            for i in range(10)
        )
        return f'<circle cx="930" cy="315" r="205" fill="none" stroke="{secondary}" stroke-width="2"/>{shapes}'
    if theme == "minimalist-pulse":
        shapes = "".join(
            f'<path d="M {760 + i * 34} 140 V {205 + (i % 4) * 48} H {785 + i * 34} V 470" fill="none" stroke="{accent if i % 2 else highlight}" stroke-width="9" stroke-linecap="round" opacity=".8"/>'
            for i in range(8)
        )
        return f'<circle cx="930" cy="315" r="180" fill="none" stroke="{secondary}" stroke-width="1"/>{shapes}'
    if theme == "dramatic-burst":
        rays = "".join(
            f'<path d="M 940 315 L {940 + 205 * math.cos(i * math.pi / 12):.1f} {315 + 205 * math.sin(i * math.pi / 12):.1f}" stroke="{accent if i % 2 else highlight}" stroke-width="7" opacity=".8"/>'
            for i in range(24)
        )
        return f'{rays}<circle cx="940" cy="315" r="88" fill="{secondary}" stroke="{highlight}" stroke-width="5"/>'
    if theme == "engraved-score":
        staff = "".join(
            f'<path d="M 755 {205 + i * 35} C 840 {190 + i * 35}, 1000 {220 + i * 35}, 1110 {205 + i * 35}" stroke="{accent}" stroke-width="3" opacity=".78"/>'
            for i in range(5)
        )
        notes = "".join(
            f'<ellipse cx="{810 + i * 70}" cy="{246 + (i % 3) * 35}" rx="12" ry="8" fill="{highlight}" transform="rotate(-22 {810 + i * 70} {246 + (i % 3) * 35})"/><path d="M {821 + i * 70} {243 + (i % 3) * 35} v -74" stroke="{highlight}" stroke-width="4"/>'
            for i in range(5)
        )
        return f'{staff}{notes}'
    if theme == "cubist-stage":
        return (
            f'<path d="M 760 470 L 900 125 L 1060 470 Z" fill="{accent}" opacity=".58"/>'
            f'<path d="M 850 470 L 1010 155 L 1135 470 Z" fill="{secondary}" opacity=".8"/>'
            f'<path d="M 765 375 L 1030 230 L 1110 420 L 875 490 Z" fill="{highlight}" opacity=".72"/>'
        )
    if theme == "sound-wave":
        bars = "".join(
            f'<rect x="{760 + i * 31}" y="{315 - height}" width="16" height="{height * 2}" rx="8" fill="{accent if i % 2 else highlight}" opacity=".88"/>'
            for i, height in enumerate([25, 55, 96, 142, 175, 136, 88, 48, 120, 166, 112, 62])
        )
        return f'<circle cx="940" cy="315" r="196" fill="none" stroke="{secondary}" stroke-width="2"/>{bars}'
    if theme == "summer-bloom":
        petals = "".join(
            f'<ellipse cx="940" cy="205" rx="38" ry="92" fill="{accent if i % 2 else highlight}" opacity=".76" transform="rotate({i * 45} 940 315)"/>'
            for i in range(8)
        )
        return f'{petals}<circle cx="940" cy="315" r="54" fill="{secondary}"/>'
    if theme == "waltz-spiral":
        return (
            f'<path d="M 770 360 C 770 140 1110 145 1110 330 C 1110 485 825 490 825 320 C 825 205 1050 205 1050 330 C 1050 410 900 410 900 320" fill="none" stroke="{accent}" stroke-width="11" stroke-linecap="round"/>'
            f'<circle cx="900" cy="320" r="14" fill="{highlight}"/>'
        )
    if theme == "opera-spotlight":
        return (
            f'<path d="M 920 90 L 730 510 H 1130 Z" fill="{highlight}" opacity=".2"/>'
            f'<circle cx="920" cy="310" r="160" fill="none" stroke="{accent}" stroke-width="5"/>'
            f'<circle cx="920" cy="310" r="125" fill="none" stroke="{secondary}" stroke-width="2"/>'
            f'<path d="M 755 115 Q 805 315 755 515 M 1085 115 Q 1035 315 1085 515" fill="none" stroke="{accent}" stroke-width="14" opacity=".8"/>'
        )
    if theme == "winter-journey":
        flakes = "".join(
            f'<g transform="translate({790 + (i % 4) * 90} {180 + (i // 4) * 130})" stroke="{accent if i % 2 else highlight}" stroke-width="4" opacity=".86"><path d="M -22 0 H 22 M 0 -22 V 22 M -16 -16 L 16 16 M 16 -16 L -16 16"/></g>'
            for i in range(12)
        )
        return f'<path d="M 755 455 Q 870 375 955 430 T 1120 390" fill="none" stroke="{secondary}" stroke-width="7"/>{flakes}'
    if theme == "baroque-ornament":
        return (
            f'<path d="M 765 420 C 765 250 930 250 930 350 C 930 430 835 430 835 360 C 835 315 895 315 895 355 M 1115 205 C 1115 375 950 375 950 275 C 950 195 1045 195 1045 265 C 1045 310 985 310 985 270" fill="none" stroke="{accent}" stroke-width="9"/>'
            f'<circle cx="765" cy="420" r="14" fill="{highlight}"/><circle cx="1115" cy="205" r="14" fill="{highlight}"/>'
        )
    if theme == "symphonic-rings":
        return (
            f'<circle cx="940" cy="315" r="190" fill="none" stroke="{accent}" stroke-width="3"/>'
            f'<circle cx="940" cy="315" r="150" fill="none" stroke="{secondary}" stroke-width="8"/>'
            f'<circle cx="940" cy="315" r="105" fill="none" stroke="{highlight}" stroke-width="3"/>'
            f'<path d="M 800 315 C 850 210 900 420 950 315 S 1050 210 1090 315" fill="none" stroke="{accent}" stroke-width="7"/>'
        )
    raise ValueError(f"unknown illustration theme: {theme}")


def build_svg(month_number: int, selected_date: date) -> str:
    selection = SELECTIONS[month_number]
    month = selection["month"]
    title = selection["selection"]
    celebration = selection["celebration"]
    background, foreground, accent, secondary, panel = selection["palette"]
    image_description = (
        f"{month} {selected_date.year}: {title} — {celebration}"
    )
    esc = html.escape
    motif = motif_art(selection["theme"], accent, secondary, panel)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="poster-title poster-desc" data-theme="{selection["theme"]}">
  <title id="poster-title">{esc(image_description)}</title>
  <desc id="poster-desc">An original {selection["theme"]} concert poster for {esc(title)}.</desc>
  <rect width="1200" height="630" fill="{background}"/>
  <path d="M0 0H1200V18H0Z" fill="{accent}"/>
  <path d="M0 612H1200V630H0Z" fill="{secondary}"/>
  <circle cx="940" cy="315" r="255" fill="{panel}" opacity=".44"/>
  <g>{motif}</g>
  <path d="M74 94H680" stroke="{secondary}" stroke-width="2"/>
  <text x="78" y="78" fill="{accent}" font-family="Georgia, 'Times New Roman', serif" font-size="21" letter-spacing="5">{esc(month.upper())} {selected_date.year}</text>
  <text x="78" y="198" fill="{foreground}" font-family="Georgia, 'Times New Roman', serif" font-size="58" font-weight="bold">COMPOSER</text>
  <text x="78" y="266" fill="{foreground}" font-family="Georgia, 'Times New Roman', serif" font-size="58" font-weight="bold">OF THE MONTH</text>
  <path d="M80 304H495" stroke="{accent}" stroke-width="4"/>
  <text x="80" y="370" fill="{foreground}" font-family="Georgia, 'Times New Roman', serif" font-size="39">{esc(title)}</text>
  <text x="80" y="430" fill="{accent}" font-family="Arial, Helvetica, sans-serif" font-size="17" letter-spacing="3">CELEBRATION</text>
  <text x="80" y="470" fill="{foreground}" font-family="Arial, Helvetica, sans-serif" font-size="24">{esc(celebration)}</text>
  <text x="80" y="552" fill="{secondary}" font-family="Arial, Helvetica, sans-serif" font-size="14" letter-spacing="4">A YEAR IN MUSIC  ·  2027</text>
</svg>
'''


def render_readme_section(month_number: int, selected_date: date) -> str:
    selection = SELECTIONS[month_number]
    alt_text = html.escape(
        f"{selection['month']} {selected_date.year}: "
        f"{selection['selection']} — {selection['celebration']}",
        quote=True,
    )
    return (
        '<p align="center"><img src="./assets/composer-of-the-month.svg" '
        f'alt="{alt_text}" width="100%"></p>'
    )


def update_readme(root: Path, month_number: int, selected_date: date) -> bool:
    readme_path = root / "README.md"
    if not readme_path.is_file():
        raise FileNotFoundError(f"README not found: {readme_path}")
    with readme_path.open(encoding="utf-8", newline="") as readme_file:
        readme = readme_file.read()
    if readme.count(START_MARKER) != 1 or readme.count(END_MARKER) != 1:
        raise ValueError("README must contain each Composer of the Month marker exactly once")

    pattern = re.compile(
        rf"(?m)^({re.escape(START_MARKER)})\r?\n.*?^({re.escape(END_MARKER)})(?=\r?$)",
        re.DOTALL,
    )
    if not pattern.search(readme):
        raise ValueError("Composer of the Month markers are missing, malformed, or out of order")
    line_ending = "\r\n" if "\r\n" in readme else "\n"
    updated = pattern.sub(
        lambda match: (
            f"{match.group(1)}{line_ending}"
            f"{render_readme_section(month_number, selected_date)}{line_ending}"
            f"{match.group(2)}"
        ),
        readme,
        count=1,
    )

    changed = False
    poster_path = root / POSTER_RELATIVE_PATH
    poster = build_svg(month_number, selected_date)
    if not poster_path.is_file() or poster_path.read_text(encoding="utf-8") != poster:
        poster_path.parent.mkdir(parents=True, exist_ok=True)
        poster_path.write_text(poster, encoding="utf-8", newline="\n")
        changed = True
    if updated != readme:
        readme_path.write_text(updated, encoding="utf-8", newline="")
        changed = True
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", help="preview a date in 2027 (YYYY-MM-DD)")
    args = parser.parse_args(argv)
    try:
        selected_date = parse_date(args.date)
        changed = update_readme(
            Path(__file__).resolve().parents[2],
            selected_date.month,
            selected_date,
        )
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))
    print("Composer of the Month updated." if changed else "Composer of the Month is already current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

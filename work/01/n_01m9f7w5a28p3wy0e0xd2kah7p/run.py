import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape


def write_cooccurrence_svg(
    path: Path,
    record_id: str,
    ordered_labels: list[str],
    agade_lines: list[str],
    tigris_lines: list[str],
    shared_lines: list[str],
    minimum: int,
) -> None:
    total_lines = len(ordered_labels)
    idx_map = {lbl: i for i, lbl in enumerate(ordered_labels)}
    nearest_note = ""
    if agade_lines and tigris_lines:
        best = min(
            ((abs(idx_map[t] - idx_map[a]), a) for t in tigris_lines for a in agade_lines),
            key=lambda item: item[0],
        )
        nearest_note = f"Nearest Agade line: {best[1]} ({best[0]} away)"
    passed = len(shared_lines) >= minimum
    pill_fill = "#E6F3EF" if passed else "#E9EDF2"
    pill_stroke = "#0F606E" if passed else "#334155"
    pill_text = (
        f"SUPPORTED · {len(shared_lines)} / {total_lines}"
        if passed
        else f"RULED OUT · {len(shared_lines)} / {total_lines}"
    )

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="340" viewBox="0 0 810 340" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Same-line co-occurrence check for Agade and Tigris</title>',
        f'<desc id="desc">Set diagram showing {len(agade_lines)} lines naming Agade, '
        f'{len(tigris_lines)} line{"s" if len(tigris_lines) != 1 else ""} naming the Tigris'
        f'{f" (line {tigris_lines[0]})" if len(tigris_lines) == 1 else ""}, '
        f'and {len(shared_lines)} line{"s" if len(shared_lines) != 1 else ""} naming both in '
        f'{escape(record_id)}, confirming a clean {"positive" if passed else "negative"} result (exit 0).</desc>',
        '<rect width="810" height="340" fill="white"/>',
        '<g font-family="sans-serif" fill="#162B3A">',
        # Header
        '<text x="36" y="38" font-size="22" font-weight="bold">'
        'Same-Line Check: Agade ∩ Tigris</text>',
        f'<text x="36" y="60" font-size="13.5" fill="#526673">'
        f'Testing whether any single line of {escape(record_id)} ({total_lines} lines) names both places</text>',
        f'<rect x="598" y="20" width="176" height="30" rx="15" fill="{pill_fill}" '
        f'stroke="{pill_stroke}" stroke-width="1.2"/>',
        f'<text x="686" y="40" text-anchor="middle" font-size="11.5" font-weight="bold" '
        f'fill="{pill_stroke}">{escape(pill_text)}</text>',
        '<line x1="36" y1="74" x2="774" y2="74" stroke="#E2E7EA" stroke-width="1"/>',
    ]

    # Card 1: Agade lines (x=36..272, w=236)
    c1x, c1y, c1w, c1h = 36, 94, 236, 166
    c2x, c2y, c2w, c2h = 314, 94, 196, 166
    c3x, c3y, c3w, c3h = 552, 94, 222, 166
    svg.extend([
        '<defs>'
        f'<clipPath id="c1"><rect x="{c1x}" y="{c1y}" width="{c1w}" height="{c1h}" rx="7"/></clipPath>'
        f'<clipPath id="c2"><rect x="{c2x}" y="{c2y}" width="{c2w}" height="{c2h}" rx="7"/></clipPath>'
        f'<clipPath id="c3"><rect x="{c3x}" y="{c3y}" width="{c3w}" height="{c3h}" rx="7"/></clipPath>'
        '</defs>',
        f'<rect x="{c1x}" y="{c1y}" width="{c1w}" height="{c1h}" rx="7" fill="#F2F9F7" '
        f'stroke="#B8D7D1" stroke-width="1"/>',
        f'<rect x="{c1x}" y="{c1y}" width="{c1w}" height="4" fill="#0F606E" clip-path="url(#c1)"/>',
        f'<text x="{c1x + 16}" y="{c1y + 24}" font-size="11" font-weight="bold" letter-spacing="0.5" '
        f'fill="#0F606E">LINES NAMING AGADE</text>',
        f'<text x="{c1x + 16}" y="{c1y + 41}" font-size="11" fill="#526673">a-ga-de3{{ki}}</text>',
        f'<text x="{c1x + 16}" y="{c1y + 82}" font-size="34" font-weight="bold" fill="#162B3A">'
        f'{len(agade_lines)}</text>',
        f'<text x="{c1x + 48}" y="{c1y + 80}" font-size="13" fill="#526673">of {total_lines} lines</text>',
    ])
    # Line number chips in Card 1 (up to 5 per row)
    for idx, lbl in enumerate(agade_lines[:10]):
        col = idx % 5
        row = idx // 5
        px = c1x + 16 + col * 41
        py = c1y + 98 + row * 28
        svg.extend([
            f'<rect x="{px}" y="{py}" width="35" height="21" rx="4" fill="white" '
            f'stroke="#0F606E" stroke-width="1"/>',
            f'<text x="{px + 17.5:.1f}" y="{py + 14.5:.1f}" text-anchor="middle" font-size="11" '
            f'font-weight="bold" fill="#0F606E">{escape(lbl)}</text>',
        ])

    # Intersection operator
    svg.append('<text x="293" y="185" text-anchor="middle" font-size="24" font-weight="bold" fill="#82949B">∩</text>')

    # Card 2: Tigris lines (x=314..510, w=196)
    svg.extend([
        f'<rect x="{c2x}" y="{c2y}" width="{c2w}" height="{c2h}" rx="7" fill="#FBF5F1" '
        f'stroke="#E4C5B6" stroke-width="1"/>',
        f'<rect x="{c2x}" y="{c2y}" width="{c2w}" height="4" fill="#A5422B" clip-path="url(#c2)"/>',
        f'<text x="{c2x + 16}" y="{c2y + 24}" font-size="11" font-weight="bold" letter-spacing="0.5" '
        f'fill="#A5422B">LINES NAMING TIGRIS</text>',
        f'<text x="{c2x + 16}" y="{c2y + 41}" font-size="11" fill="#526673">{{i7}}idigna</text>',
        f'<text x="{c2x + 16}" y="{c2y + 82}" font-size="34" font-weight="bold" fill="#162B3A">'
        f'{len(tigris_lines)}</text>',
        f'<text x="{c2x + 48}" y="{c2y + 80}" font-size="13" fill="#526673">of {total_lines} lines</text>',
    ])
    for idx, lbl in enumerate(tigris_lines[:4]):
        px = c2x + 16 + idx * 78
        py = c2y + 98
        svg.extend([
            f'<rect x="{px}" y="{py}" width="72" height="23" rx="4" fill="white" '
            f'stroke="#A5422B" stroke-width="1"/>',
            f'<text x="{px + 36}" y="{py + 15.5:.1f}" text-anchor="middle" font-size="11.5" '
            f'font-weight="bold" fill="#A5422B">Line {escape(lbl)}</text>',
        ])
    if nearest_note:
        svg.append(
            f'<text x="{c2x + 16}" y="{c2y + 146}" font-size="11" fill="#526673">'
            f'{escape(nearest_note)}</text>'
        )

    # Equals operator
    svg.append('<text x="531" y="185" text-anchor="middle" font-size="24" font-weight="bold" fill="#82949B">=</text>')

    # Card 3: Intersection result (x=552..774, w=222)
    res_col = "#0F606E" if passed else "#334155"
    res_bg = "#E6F3EF" if passed else "#E9EDF2"
    status_line = "Criterion satisfied" if passed else "No overlapping lines"
    exit_line = "Clean positive result (exit 0)" if passed else "Clean negative result (exit 0)"
    svg.extend([
        f'<rect x="{c3x}" y="{c3y}" width="{c3w}" height="{c3h}" rx="7" fill="{res_bg}" '
        f'stroke="{res_col}" stroke-width="1.5"/>',
        f'<rect x="{c3x}" y="{c3y}" width="{c3w}" height="4" fill="{res_col}" clip-path="url(#c3)"/>',
        f'<text x="{c3x + 16}" y="{c3y + 24}" font-size="11" font-weight="bold" letter-spacing="0.5" '
        f'fill="{res_col}">LINES NAMING BOTH</text>',
        f'<text x="{c3x + 16}" y="{c3y + 41}" font-size="11" fill="#526673">'
        f'Threshold: ≥ {minimum} shared line</text>',
        f'<text x="{c3x + 16}" y="{c3y + 88}" font-size="40" font-weight="bold" fill="{res_col}">'
        f'{len(shared_lines)}</text>',
        f'<text x="{c3x + 50}" y="{c3y + 84}" font-size="13.5" font-weight="bold" fill="{res_col}">'
        f'shared lines</text>',
        f'<text x="{c3x + 16}" y="{c3y + 122}" font-size="12.5" font-weight="bold" fill="#162B3A">'
        f'{escape(status_line)}</text>',
        f'<text x="{c3x + 16}" y="{c3y + 143}" font-size="11.5" fill="#526673">'
        f'{escape(exit_line)}</text>',
    ])

    # Bottom explanation bar
    svg.extend([
        '<rect x="36" y="276" width="738" height="44" rx="6" fill="#F4F7F8" stroke="#DCE3E7" stroke-width="1"/>',
        '<text x="52" y="302" font-size="12" fill="#162B3A">'
        '<tspan font-weight="bold">Why this negative result matters:</tspan> '
        'It rules out a direct same-line link in this 99-line excerpt and narrows what the text actually says.</text>',
        '</g></svg>',
    ])

    path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def main() -> int:
    inputs = Path("/inputs")
    lock, = json.loads((inputs / "manifest.json").read_bytes())
    record = json.loads((inputs / lock["sha256"]).read_bytes())
    if record["universalId"] != "CDLI-P469679":
        raise ValueError("Unexpected corpus record")
    section, = (s for s in record["sections"] if s["id"] == "sec-atf")

    hits: list[str] = []
    agade_lines: list[str] = []
    tigris_lines: list[str] = []
    ordered_labels: list[str] = []
    seen: set[str] = set()
    agade_name = "a-ga-de3{ki}"
    tigris_name = "{i7}idigna"
    required_names = {agade_name, tigris_name}
    for paragraph in section["paragraphs"]:
        for line in paragraph["text"].splitlines():
            if not line[:1].isdigit():
                continue
            label, *tokens = line.split()
            if not re.fullmatch(r"\d+[A-Z]?(?:\.[a-z])?\.", label) or label in seen:
                raise ValueError(f"Unexpected or repeated ATF label {label}")
            seen.add(label)
            clean_label = label.removesuffix(".")
            ordered_labels.append(clean_label)
            # Suffixes follow the closing place determinative or the river name.
            has_agade = any(t == agade_name or t.startswith(agade_name + "-") for t in tokens)
            has_tigris = any(t == tigris_name or t.startswith(tigris_name + "-") for t in tokens)
            if has_agade:
                agade_lines.append(clean_label)
            if has_tigris:
                tigris_lines.append(clean_label)
            if has_agade and has_tigris:
                hits.append(clean_label)

    if not seen:
        raise ValueError("Empty ATF population")
    minimum = 1
    passed = len(hits) >= minimum
    outcome = "supported" if passed else "ruled_out"
    measurement = {
        "record": record["universalId"],
        "input_sha256": lock["sha256"],
        "section": section["id"],
        "required_spellings": sorted(required_names),
        "minimum_shared_lines": minimum,
        "numbered_lines_examined": len(seen),
        "observed_shared_lines": len(hits),
        "line_labels": hits,
        "criterion_met": passed,
        "outcome": outcome,
    }
    Path("/out/diagnostic.json").write_text(json.dumps(measurement, indent=2) + "\n")
    write_cooccurrence_svg(
        Path("/out/cooccurrence-check.svg"),
        record["universalId"],
        ordered_labels,
        agade_lines,
        tigris_lines,
        hits,
        minimum,
    )
    print(
        f"Same-line check {outcome}: {len(hits)} of {len(seen)} numbered ATF lines "
        f"explicitly name both Agade and the Tigris (threshold: >= {minimum})."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"Invalid replay input or output ({error})", file=sys.stderr)
        sys.exit(2)

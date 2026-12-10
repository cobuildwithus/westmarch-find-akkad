import json
import re
from pathlib import Path
from xml.sax.saxutils import escape


LINE = re.compile(r"^(?P<label>\d+[A-Z]?(?:\.[a-z])?)\.\s")
NAMES = {
    "Agade": re.compile(r"(?<!\S)a-ga-de3\{ki\}(?=[\s-]|$)"),
    "Tigris": re.compile(r"(?<!\S)\{i7\}idigna(?=[\s-]|$)"),
}


def write_map_svg(
    path: Path,
    record_id: str,
    ordered_lines: list[tuple[str, list[str]]],
    counts: dict[str, int],
    translations: dict[str, str],
) -> None:
    total = len(ordered_lines)
    x_left, x_right = 36.0, 774.0
    step = (x_right - x_left) / total

    def x_center(idx: int) -> float:
        return x_left + (idx + 0.5) * step

    idx_by_label = {label: i for i, (label, _) in enumerate(ordered_lines)}
    tigris_labels = [label for label, names in ordered_lines if "Tigris" in names]
    tigris_label = tigris_labels[0]
    tigris_idx = idx_by_label[tigris_label]
    tigris_x = x_center(tigris_idx)

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="420" viewBox="0 0 810 420" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Agade and Tigris mentions in The Curse of Agade</title>',
        '<desc id="desc">Line-by-line timeline of 99 numbered lines in CDLI P469679 showing 9 Agade mentions, '
        '1 Tigris mention at line 43, and the comparative simile in lines 41 to 43.</desc>',
        '<rect width="810" height="420" fill="white"/>',
        '<g font-family="sans-serif" fill="#162B3A">',
        # Header
        '<text x="36" y="38" font-size="22" font-weight="bold">'
        'Agade &amp; Tigris in The Curse of Agade</text>',
        f'<text x="36" y="60" font-size="13.5" fill="#526673">'
        f'Pinned {escape(record_id)} excerpt · {total} numbered lines (1–96, incl. 87.a, 87.b, 93A)</text>',
        # Count pills
        '<rect x="530" y="20" width="118" height="30" rx="15" fill="#E6F3EF" stroke="#0F606E" stroke-width="1.2"/>',
        f'<text x="589" y="40" text-anchor="middle" font-size="12" font-weight="bold" fill="#0F606E">'
        f'{counts["Agade"]} Agade lines</text>',
        '<rect x="656" y="20" width="118" height="30" rx="15" fill="#FBF2ED" stroke="#A5422B" stroke-width="1.2"/>',
        f'<text x="715" y="40" text-anchor="middle" font-size="12" font-weight="bold" fill="#A5422B">'
        f'{counts["Tigris"]} Tigris line</text>',
        '<line x1="36" y1="74" x2="774" y2="74" stroke="#E2E7EA" stroke-width="1"/>',
        # Timeline heading & legend
        '<text x="36" y="100" font-size="12" font-weight="bold" letter-spacing="0.5" '
        'fill="#526673">LINE-BY-LINE MAP OF EXPLICIT SPELLINGS</text>',
        '<rect x="424" y="90" width="10" height="10" rx="2" fill="#0F606E"/>',
        '<text x="439" y="99" font-size="11.5" fill="#324754">a-ga-de3{ki} (Agade)</text>',
        '<rect x="572" y="90" width="10" height="10" rx="2" fill="#A5422B"/>',
        '<text x="587" y="99" font-size="11.5" fill="#324754">{i7}idigna (Tigris)</text>',
        '<rect x="698" y="90" width="10" height="10" rx="2" fill="#D5DEE3"/>',
        '<text x="713" y="99" font-size="11.5" fill="#526673">Other</text>',
        # Subtle strip backdrop
        '<rect x="36" y="140" width="738" height="62" rx="4" fill="#F7F9FA"/>',
    ]

    # Highlight window around lines 41-43
    if "41" in idx_by_label and "43" in idx_by_label:
        hx0 = x_center(idx_by_label["41"]) - step * 0.65
        hx1 = x_center(idx_by_label["43"]) + step * 0.65
        svg.append(
            f'<rect x="{hx0:.1f}" y="136" width="{hx1 - hx0:.1f}" height="70" rx="3" '
            f'fill="#FBF2ED" stroke="#E4C5B6" stroke-width="1"/>'
        )

    # Draw 99 barcode bars
    for i, (label, names) in enumerate(ordered_lines):
        cx = x_center(i)
        if "Tigris" in names:
            svg.append(f'<rect x="{cx - 2.9:.1f}" y="140" width="5.8" height="64" rx="2" fill="#A5422B"/>')
        elif "Agade" in names:
            svg.append(f'<rect x="{cx - 2.6:.1f}" y="144" width="5.2" height="54" rx="2" fill="#0F606E"/>')
            svg.append(
                f'<text x="{cx:.1f}" y="132" text-anchor="middle" font-size="10.8" '
                f'font-weight="bold" fill="#0F606E">{escape(label)}</text>'
            )
        else:
            svg.append(f'<rect x="{cx - 1.9:.1f}" y="155" width="3.8" height="32" rx="1.2" fill="#D5DEE3"/>')

    # Axis ticks along bottom of strip
    for tick_label, display in (("1", "Line 1"), ("20", "20"), ("40", "40"), ("60", "60"), ("80", "80"), ("96", "96")):
        if tick_label in idx_by_label:
            tx = x_center(idx_by_label[tick_label])
            anchor = "start" if tick_label == "1" else ("end" if tick_label == "96" else "middle")
            x_pos = x_left if tick_label == "1" else (x_right if tick_label == "96" else tx)
            svg.append(f'<line x1="{tx:.1f}" y1="202" x2="{tx:.1f}" y2="208" stroke="#93A4AC" stroke-width="1"/>')
            svg.append(f'<text x="{x_pos:.1f}" y="221" text-anchor="{anchor}" font-size="11" fill="#637682">{display}</text>')

    # Connector from line 43 (Tigris) to callout box
    svg.extend([
        f'<line x1="{tigris_x:.1f}" y1="206" x2="{tigris_x:.1f}" y2="250" stroke="#A5422B" stroke-width="1.8"/>',
        f'<circle cx="{tigris_x:.1f}" cy="208" r="3" fill="#A5422B"/>',
        f'<text x="{tigris_x + 9:.1f}" y="238" font-size="11.5" font-weight="bold" fill="#A5422B">'
        f'Line {escape(tigris_label)}: lone Tigris mention</text>',
    ])

    # Callout box for lines 41-43
    bx, by, bw, bh = 36, 250, 738, 144
    svg.extend([
        f'<defs><clipPath id="passage-clip"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="7"/></clipPath></defs>',
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="7" fill="#FBF5F1" '
        f'stroke="#E4C5B6" stroke-width="1"/>',
        f'<rect x="{bx}" y="{by}" width="5" height="{bh}" fill="#A5422B" clip-path="url(#passage-clip)"/>',
        f'<text x="{bx + 18}" y="{by + 23}" font-size="11.5" font-weight="bold" letter-spacing="0.4" '
        f'fill="#A5422B">CLOSEST PASSAGE · LINES 41–43 (POETIC SIMILE, NOT A RIVER ADDRESS)</text>',
    ])

    passage = (
        ("41", "Agade", "#0F606E", "#E6F3EF", translations.get("41", "")),
        ("42", "Context", "#637682", "#ECEFF1", translations.get("42", "")),
        ("43", "Tigris", "#A5422B", "#F6E2D8", translations.get("43", "")),
    )
    for idx, (lbl, tag, col, bg, text) in enumerate(passage):
        py = by + 48 + idx * 27
        svg.extend([
            f'<rect x="{bx + 18}" y="{py - 13}" width="56" height="19" rx="4" fill="{bg}"/>',
            f'<text x="{bx + 46}" y="{py}" text-anchor="middle" font-size="11" font-weight="bold" '
            f'fill="{col}">Line {escape(lbl)}</text>',
            f'<text x="{bx + 84}" y="{py}" font-size="12.5" fill="#162B3A">'
            f'“{escape(text)}”</text>',
        ])
        if tag in ("Agade", "Tigris"):
            svg.append(
                f'<text x="{bx + bw - 16}" y="{py}" text-anchor="end" font-size="11" font-weight="bold" '
                f'fill="{col}">{escape(tag)}</text>'
            )

    svg.extend([
        f'<line x1="{bx + 18}" y1="{by + 114}" x2="{bx + bw - 16}" y2="{by + 114}" stroke="#EEDAD0" stroke-width="1"/>',
        f'<text x="{bx + 18}" y="{by + 132}" font-size="11.5" fill="#526673">'
        f'Takeaway: Line 43 compares Agade’s gates to the Tigris (“like the Tigris”)—the poem alone '
        f'does not place the city on the river.</text>',
        f'<text x="36" y="411" font-size="10.5" fill="#637682">'
        f'Source: {escape(record_id)} (CC BY 4.0) · Exact determinative spellings only · '
        f'Zero lines name both Agade and the Tigris.</text>',
        '</g></svg>',
    ])

    path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def main() -> None:
    inputs = Path("/inputs")
    lock, = json.loads((inputs / "manifest.json").read_bytes())
    record = json.loads((inputs / lock["sha256"]).read_bytes())
    if record["universalId"] != "CDLI-P469679":
        raise ValueError("Unexpected corpus record")
    section, = (s for s in record["sections"] if s["id"] == "sec-atf")

    counts = dict.fromkeys(NAMES, 0)
    labels: set[str] = set()
    ordered_lines: list[tuple[str, list[str]]] = []
    translations: dict[str, list[str]] = {}
    evidence: list[dict] = []
    current = None
    last_label = None
    for paragraph in section["paragraphs"]:
        for line in paragraph["text"].splitlines():
            match = LINE.match(line)
            if match:
                label = match["label"]
                if label in labels:
                    raise ValueError(f"Duplicate numbered line {label}")
                labels.add(label)
                last_label = label
                current = None
                names = [name for name, pattern in NAMES.items() if pattern.search(line)]
                ordered_lines.append((label, names))
                if names:
                    for name in names:
                        counts[name] += 1
                    current = {
                        "line": label,
                        "paragraph": paragraph["id"],
                        "names": names,
                        "transliteration": line,
                        "translations": [],
                    }
                    evidence.append(current)
            elif line[:1].isdigit():
                raise ValueError(f"Unrecognized numbered line in {paragraph['id']}")
            elif line.startswith("#tr.en:"):
                if last_label is not None:
                    translations.setdefault(last_label, []).append(line.removeprefix("#tr.en:").strip())
                if current is not None:
                    current["translations"].append({"paragraph": paragraph["id"], "text": line})

    if not all(counts.values()):
        raise ValueError("The excerpt must attest each name to support the claim")
    result = {
        "record": record["universalId"],
        "input_sha256": lock["sha256"],
        "source": record["sourceUrl"],
        "license": record["license"],
        "section": section["id"],
        "numbered_lines_examined": len(labels),
        "matching_lines_by_name": counts,
        "evidence": evidence,
    }
    Path("/out/result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    joined_tr = {k: " ".join(v) for k, v in translations.items()}
    write_map_svg(Path("/out/agade-tigris-map.svg"), record["universalId"], ordered_lines, counts, joined_tr)


if __name__ == "__main__":
    main()

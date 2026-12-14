import json
import re
from pathlib import Path

inputs = Path("/inputs")
lock, = json.loads((inputs / "manifest.json").read_bytes())
record = json.loads((inputs / lock["sha256"]).read_bytes())
if record["universalId"] != "CDLI-P469679":
    raise ValueError("Wrong tablet")
section, = (s for s in record["sections"] if s["id"] == "sec-atf")
rows = []
for paragraph in section["paragraphs"]:
    for line in paragraph["text"].splitlines():
        match = re.match(r"^(\d+[A-Z]?(?:\.[a-z])?)\.\s+(.+)", line)
        if match:
            rows.append((match[1], match[2].split()))

labels = [label for label, words in rows]
if len(rows) != 99 or len(set(labels)) != 99 or labels[-1] != "96":
    raise ValueError("Unexpected numbered line coverage")


def positions(name):
    return [i for i, (_, words) in enumerate(rows)
            if any(w == name or w.startswith(name + "-") for w in words)]


cities = positions("a-ga-de3{ki}")
river, = positions("{i7}idigna")
distances = [min(abs(i - c) for c in cities) for i in range(len(rows))]
gap = distances[river]


def coverage(indices):
    counts = [sum(distances[i] <= radius for i in indices) for radius in range(4)]
    hits = sum(distances[i] <= gap for i in indices)
    return dict(positions=len(indices), within_0_to_3_steps=counts,
                as_close_or_closer=hits, percent=round(100 * hits / len(indices), 2))


all_rows = range(len(rows))
primary = coverage(all_rows)
rare = 20 * primary["as_close_or_closer"] <= len(rows)
result = {
    "claimedState": "supported" if rare else "ruled_out",
    "criterion": "At most 5% of all positions as close as the Tigris or closer",
    "agade_lines": [labels[c] for c in cities],
    "tigris_line": labels[river],
    "same_line_count": int(gap == 0),
    "nearest_steps": gap,
    "all": primary,
    "excluding_agade": coverage([i for i in all_rows if i not in cities]),
    "ordinal_rows_34_to_66": coverage(range(33, 66)),
}
Path("/out/result.json").write_text(json.dumps(result, indent=2) + "\n")

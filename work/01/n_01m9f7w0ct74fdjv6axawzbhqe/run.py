import json
import re
from pathlib import Path


LINE = re.compile(r"^(?P<label>\d+[A-Z]?(?:\.[a-z])?)\.\s")
NAMES = {
    "Agade": re.compile(r"(?<!\S)a-ga-de3\{ki\}(?=[\s-]|$)"),
    "Tigris": re.compile(r"(?<!\S)\{i7\}idigna(?=[\s-]|$)"),
}


def main() -> None:
    inputs = Path("/inputs")
    lock, = json.loads((inputs / "manifest.json").read_bytes())
    record = json.loads((inputs / lock["sha256"]).read_bytes())
    if record["universalId"] != "CDLI-P469679":
        raise ValueError("Unexpected corpus record")
    section, = (s for s in record["sections"] if s["id"] == "sec-atf")

    counts = dict.fromkeys(NAMES, 0)
    labels: set[str] = set()
    evidence: list[dict] = []
    current = None
    for paragraph in section["paragraphs"]:
        for line in paragraph["text"].splitlines():
            match = LINE.match(line)
            if match:
                label = match["label"]
                if label in labels:
                    raise ValueError(f"Duplicate numbered line {label}")
                labels.add(label)
                current = None
                names = [name for name, pattern in NAMES.items() if pattern.search(line)]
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
            elif current is not None and line.startswith("#tr.en:"):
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


if __name__ == "__main__":
    main()

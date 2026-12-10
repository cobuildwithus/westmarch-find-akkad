import json
import re
import sys
from pathlib import Path


def main() -> int:
    inputs = Path("/inputs")
    lock, = json.loads((inputs / "manifest.json").read_bytes())
    record = json.loads((inputs / lock["sha256"]).read_bytes())
    if record["universalId"] != "CDLI-P469679":
        raise ValueError("Unexpected corpus record")
    section, = (s for s in record["sections"] if s["id"] == "sec-atf")

    hits: list[str] = []
    seen: set[str] = set()
    required_names = {"a-ga-de3{ki}", "{i7}idigna"}
    for paragraph in section["paragraphs"]:
        for line in paragraph["text"].splitlines():
            if not line[:1].isdigit():
                continue
            label, *tokens = line.split()
            if not re.fullmatch(r"\d+[A-Z]?(?:\.[a-z])?\.", label) or label in seen:
                raise ValueError(f"Unexpected or repeated ATF label {label}")
            seen.add(label)
            # Suffixes follow the closing place determinative or the river name.
            if all(any(t == name or t.startswith(name + "-") for t in tokens)
                   for name in required_names):
                hits.append(label.removesuffix("."))

    if not seen:
        raise ValueError("Empty ATF population")
    minimum = 1
    passed = len(hits) >= minimum
    measurement = {
        "record": record["universalId"],
        "input_sha256": lock["sha256"],
        "section": section["id"],
        "required_spellings": sorted(required_names),
        "minimum_shared_lines": minimum,
        "numbered_lines_examined": len(seen),
        "observed_shared_lines": len(hits),
        "line_labels": hits,
        "outcome": "pass" if passed else "fail",
    }
    Path("/out/diagnostic.json").write_text(json.dumps(measurement, indent=2) + "\n")
    if not passed:
        print(f"Same-line criterion failed. {len(hits)} of {len(seen)} numbered ATF lines "
              f"explicitly name both Agade and the Tigris. At least {minimum} required.",
              file=sys.stderr)
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"Invalid replay input or output ({error})", file=sys.stderr)
        sys.exit(2)

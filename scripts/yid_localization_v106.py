"""Run the E104 localization rule once using E105's documented destination."""
import json
from pathlib import Path
from zipfile import ZipFile

from verify_sacred_texts_route_v105 import main as verify_route
from yid_local_intake_v104 import LEDGER, ROOT, ZIP, digest, intake, match, now, read, summarize, write

REG = "experiments/yid_localization_v106.json"
OUT = "runs/000106_yid_localization/"
EXTRACTED = "data/v106/extracted.txt"


def main():
    registration = read(REG)
    for path, expected in registration["hashes"].items():
        assert digest(path) == expected, path
    verify_route()
    legacy, destination = read("data/v105/intent.json")["urls"]
    assert legacy == read("data/v103/selection.json")["selected_url"]
    historical = read("runs/000104_yid_local_intake/intake.json")
    assert historical["origins"] == [destination] and not historical["admissible"]
    report = {"target_denominator": 30, "comparison_executed": False, "network_requests": 0,
              "pairing_runs": 0, "replication_panels_admitted": 0,
              "semantic_benchmark_qualifying_works": 0}
    (ROOT / OUT).mkdir()
    receipt, text = intake(destination)
    write(OUT + "intake.json", receipt)
    if receipt["admissible"]:
        # E104's sealed custody verifier checks both metadata fields against saved-from.
        from verify_yid_local_intake_v104 import main as verify_custody
        verify_custody()
        assert receipt["origins"] == [destination]
        (ROOT / EXTRACTED).parent.mkdir()
        with (ROOT / EXTRACTED).open("x", encoding="utf-8") as handle:
            handle.write(text)
        write(OUT + "scope.json", {"view": "whole_saved_html_text",
                                  "extracted_sha256": digest(EXTRACTED),
                                  "frozen_at_utc": now(), "targets_loaded": False})
        article = next(row for row in read(LEDGER)["articles"] if row["number"] == 4)
        spans = [part["candidate_english_span"] for part in article["parts"] if part.get("paired_candidate")]
        assert len(spans) == registration["target_denominator"] == 30
        with ZipFile(ROOT / ZIP) as archive:
            package = archive.read(article["member"]).decode("utf-8")
        matches = match(text, [(i, span, package[slice(*span)]) for i, span in enumerate(spans, 1)])
        write(OUT + "matches.json", matches)
        report.update(summarize(matches), comparison_executed=True)
    write(OUT + "report.json", report)
    print(json.dumps({"intake": receipt, "report": report}, indent=2))


if __name__ == "__main__":
    main()

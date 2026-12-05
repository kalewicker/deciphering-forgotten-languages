"""Measure token edit distances for the fixed E106 source and target spans."""
from datetime import datetime, timezone
import json
from zipfile import ZipFile

from yid_local_intake_v104 import LEDGER, ROOT, ZIP, digest, read, words, write

REG = "experiments/yid_gap_diagnostic_v107.json"
OUT = "runs/000107_yid_gap_diagnostic/"
EXTRACTED = "data/v106/extracted.txt"


def best_span(query, source, offset):
    # Track the earliest source start among tied alignments at each cell.
    previous = [(0, j) for j in range(len(source) + 1)]
    for i, token in enumerate(query, 1):
        current = [(i, 0)]
        for j, value in enumerate(source, 1):
            deletion, deletion_start = previous[j]
            insertion, insertion_start = current[-1]
            diagonal, diagonal_start = previous[j - 1]
            current.append(min((deletion + 1, deletion_start),
                               (insertion + 1, insertion_start),
                               (diagonal + (token != value), diagonal_start)))
        previous = current
    distance = min(cost for cost, _ in previous)
    ends = [j for j, (cost, _) in enumerate(previous) if cost == distance]
    first_end = ends[0]
    start = previous[first_end][1]
    return {"distance": distance, "witness": [offset + start, offset + first_end],
            "optimal_ends": [offset + j for j in ends],
            "small_edit": start < first_end and distance * 5 <= len(query)}


def inputs():
    article = next(row for row in read(LEDGER)["articles"] if row["number"] == 4)
    with ZipFile(ROOT / ZIP) as archive:
        package = archive.read(article["member"]).decode("utf-8")
    spans = [part["candidate_english_span"] for part in article["parts"] if part.get("paired_candidate")]
    ledger = read("runs/000106_yid_localization/matches.json")
    assert len(spans) == len(ledger) == 30
    assert [r["ordinal"] for r in ledger] == list(range(1, 31))
    assert [r["package_span"] for r in ledger] == spans
    queries = [words(package[slice(*span)]) for span in spans]
    source = words((ROOT / EXTRACTED).read_text())
    anchors = {r["ordinal"]: r["token_spans"][0] for r in ledger if len(r["token_spans"]) == 1}
    assert len(anchors) == 12
    assert all(anchors[a][1] <= anchors[b][0] for a, b in zip(anchors, list(anchors)[1:]))
    assert all(len(r["token_spans"]) in (0, 1) for r in ledger)
    return queries, source, anchors


def summarize(rows):
    misses = [row for row in rows if row["gap"] is not None]
    return {
        "panel_rows": len(rows), "original_misses": len(misses),
        "positive_controls": len(rows) - len(misses),
        "whole_source_small_edit_misses": sum(row["whole"]["small_edit"] for row in misses),
        "anchor_gap_small_edit_misses": sum(row["gap"]["small_edit"] for row in misses),
        "empty_anchor_gaps": sum(a == b for a, b in (row["gap_bounds"] for row in misses)),
        "whole_source_tied_best_endings": sum(len(row["whole"]["optimal_ends"]) > 1 for row in misses),
        "anchor_gap_tied_best_endings": sum(len(row["gap"]["optimal_ends"]) > 1 for row in misses),
        "pairing_runs": 0, "network_requests": 0, "replication_panels_admitted": 0,
    }


def main():
    reg = read(REG)
    for path, expected in reg["hashes"].items():
        assert digest(path) == expected, path
    (ROOT / OUT).mkdir()
    queries, source, anchors = inputs()
    rows = []
    for ordinal, query in enumerate(queries, 1):
        whole = best_span(query, source, 0)
        gap = bounds = None
        if ordinal in anchors:
            assert whole["distance"] == 0 and whole["witness"] == anchors[ordinal]
            assert whole["optimal_ends"] == [anchors[ordinal][1]]
        else:
            left = max((end for i, (_, end) in anchors.items() if i < ordinal), default=0)
            right = min((start for i, (start, _) in anchors.items() if i > ordinal), default=len(source))
            assert left <= right
            bounds = [left, right]
            gap = best_span(query, source[left:right], left)
        rows.append({"ordinal": ordinal, "query_tokens": len(query), "whole": whole,
                     "gap_bounds": bounds, "gap": gap})
    report = summarize(rows)
    write(OUT + "diagnostic.json", rows)
    write(OUT + "report.json", report)
    write(OUT + "manifest.json", {
        "completed_at_utc": datetime.now(timezone.utc).isoformat(), "registration_sha256": digest(REG),
        "hashes": {p: digest(p) for p in (OUT + "diagnostic.json", OUT + "report.json")},
    })
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

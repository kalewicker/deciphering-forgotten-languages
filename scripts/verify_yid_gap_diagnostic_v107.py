"""Verify E107 with integer-only distance tables and reversed search."""
import json

from yid_gap_diagnostic_v107 import OUT, REG, inputs
from yid_local_intake_v104 import digest, read


def final_costs(query, text, free_prefix):
    costs = [0] * (len(text) + 1) if free_prefix else list(range(len(text) + 1))
    for i, token in enumerate(query, 1):
        diagonal = costs[0]
        costs[0] = i
        for j, other in enumerate(text, 1):
            above = costs[j]
            costs[j] = min(costs[j - 1] + 1, above + 1, diagonal + int(token != other))
            diagonal = above
    return costs


def verify_span(query, source, left, right, record):
    portion = source[left:right]
    # Reverse both sequences to obtain the same minimum over all spans.
    distance = min(final_costs(query[::-1], portion[::-1], True))
    assert distance == record["distance"]
    # Confirm all tied ends and the earliest-start witness at the first end.
    costs = final_costs(query, portion, True)
    ends = [left + i for i, value in enumerate(costs) if value == distance]
    assert record["optimal_ends"] == ends
    a, b = record["witness"]
    assert left <= a <= b <= right and b == ends[0]
    assert final_costs(query, source[a:b], False)[-1] == distance
    reversed_prefix = source[left:b][::-1]
    starts = final_costs(query[::-1], reversed_prefix, False)
    assert a == min(b - i for i, value in enumerate(starts) if value == distance)
    assert record["small_edit"] == (a < b and 5 * distance <= len(query))


def main():
    reg = read(REG)
    manifest = read(OUT + "manifest.json")
    assert reg["registered_at_utc"] <= manifest["completed_at_utc"]
    assert digest(REG) == manifest["registration_sha256"]
    for mapping in (reg["hashes"], manifest["hashes"]):
        for path, expected in mapping.items():
            assert digest(path) == expected, path
    queries, source, anchors = inputs()
    rows = read(OUT + "diagnostic.json")
    misses = []
    for i, (query, row) in enumerate(zip(queries, rows, strict=True), 1):
        assert row["ordinal"] == i and row["query_tokens"] == len(query)
        verify_span(query, source, 0, len(source), row["whole"])
        if i in anchors:
            assert row["whole"]["distance"] == 0 and row["whole"]["witness"] == anchors[i]
            assert row["gap"] is None and row["gap_bounds"] is None
            continue
        assert row["whole"]["distance"] > 0
        previous = next((anchors[j][1] for j in range(i - 1, 0, -1) if j in anchors), 0)
        following = next((anchors[j][0] for j in range(i + 1, 31) if j in anchors), len(source))
        assert row["gap_bounds"] == [previous, following]
        verify_span(query, source, previous, following, row["gap"])
        misses.append(row)
    report = read(OUT + "report.json")
    expected = {
        "panel_rows": len(rows), "original_misses": len(misses),
        "positive_controls": len(anchors),
        "empty_anchor_gaps": sum(a == b for a, b in (r["gap_bounds"] for r in misses)),
        "whole_source_small_edit_misses": sum(r["whole"]["small_edit"] for r in misses),
        "anchor_gap_small_edit_misses": sum(r["gap"]["small_edit"] for r in misses),
        "whole_source_tied_best_endings": sum(len(r["whole"]["optimal_ends"]) > 1 for r in misses),
        "anchor_gap_tied_best_endings": sum(len(r["gap"]["optimal_ends"]) > 1 for r in misses),
        "pairing_runs": 0, "network_requests": 0, "replication_panels_admitted": 0,
    }
    assert report == expected and len(misses) == reg["original_miss_denominator"] == 18
    print(json.dumps({"verified": True, **report}))


if __name__ == "__main__":
    main()

"""Check joint maxima by processing queries backward with a free-prefix search."""
import json

from verify_yid_gap_diagnostic_v107 import final_costs
from yid_gap_diagnostic_v107 import inputs
from yid_joint_alignment_v108 import OUT, PREVIOUS, REG, VIEWS
from yid_local_intake_v104 import digest, read


def backward_maximum(rows, queries, source, left, right, view):
    latest_start = {0: right}
    for row in reversed(rows):
        pattern = queries[row["ordinal"] - 1]
        limit = len(pattern) // 5
        if view == "at_individual_minimum":
            limit = min(limit, row["individual_minimum"])
        updated = latest_start.copy()
        for count, boundary in latest_start.items():
            costs = final_costs(pattern[::-1], source[left:boundary][::-1], True)
            earliest = next((i for i, cost in enumerate(costs) if cost <= limit), None)
            if earliest is not None:
                start = boundary - earliest
                updated[count + 1] = max(updated.get(count + 1, left), start)
        latest_start = updated
    return max(latest_start)


def main():
    reg = read(REG)
    manifest = read(OUT + "manifest.json")
    assert digest(REG) == manifest["registration_sha256"]
    assert reg["registered_at_utc"] <= manifest["completed_at_utc"]
    for mapping in (reg["hashes"], manifest["hashes"]):
        for path, expected in mapping.items():
            assert digest(path) == expected, path
    queries, source, anchors = inputs()
    prior = {row["ordinal"]: row for row in read(PREVIOUS) if row["gap"] is not None}
    ledger = read(OUT + "ledger.json")
    all_rows = [row["ordinal"] for gap in ledger for row in gap["rows"]]
    assert sorted(all_rows) == sorted(prior) and len(all_rows) == reg["original_miss_denominator"] == 18
    assert len(anchors) + len(all_rows) == reg["target_denominator"] == 30
    assert len({tuple(gap["bounds"]) for gap in ledger}) == len(ledger)
    totals = {view: [] for view in VIEWS}
    span_count = 0
    eligible = 0
    for gap in ledger:
        left, right = gap["bounds"]
        rows = gap["rows"]
        assert [r["ordinal"] for r in rows] == sorted(r["ordinal"] for r in rows)
        by_ordinal = {row["ordinal"]: row for row in rows}
        for row in rows:
            previous = prior[row["ordinal"]]
            query = queries[row["ordinal"] - 1]
            assert previous["gap_bounds"] == gap["bounds"]
            assert previous["gap"]["distance"] == row["individual_minimum"]
            assert previous["gap"]["small_edit"] == bool(row["spans"])
            assert len({tuple(hit[:2]) for hit in row["spans"]}) == len(row["spans"])
            for begin, end, distance in row["spans"]:
                assert left <= begin < end <= right
                assert final_costs(query, source[begin:end], False)[-1] == distance <= len(query) // 5
            eligible += bool(row["spans"])
            span_count += len(row["spans"])
        for view in VIEWS:
            chain = gap["chains"][view]
            assert len(chain) == backward_maximum(rows, queries, source, left, right, view)
            boundary = left
            previous_ordinal = 0
            for ordinal, begin, end, distance in chain:
                assert ordinal > previous_ordinal and begin >= boundary
                assert [begin, end, distance] in by_ordinal[ordinal]["spans"]
                if view == "at_individual_minimum":
                    assert distance == by_ordinal[ordinal]["individual_minimum"]
                previous_ordinal, boundary = ordinal, end
                totals[view].append(ordinal)
    report = read(OUT + "report.json")
    assert report["fixed_exact_anchors"] == len(anchors)
    assert report["gaps"] == len(ledger) and report["original_misses"] == len(all_rows)
    assert report["eligible_misses_individually"] == eligible
    for view, assigned in totals.items():
        assert report["views"][view] == {
            "jointly_assigned_misses": len(assigned),
            "total_with_exact_anchors": len(assigned) + len(anchors),
            "unassigned_miss_ordinals": sorted(set(prior) - set(assigned)),
        }
    assert report["pairing_runs"] == report["replication_panels_admitted"] == 0
    print(json.dumps({"verified": True, "verified_near_spans": span_count, **report}))


if __name__ == "__main__":
    main()

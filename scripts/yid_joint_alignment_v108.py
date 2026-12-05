"""Find an ordered, disjoint chain across the frozen E107 anchor gaps."""
from collections import defaultdict
import json

from yid_gap_diagnostic_v107 import inputs
from yid_local_intake_v104 import ROOT, digest, now, read, write

REG = "experiments/yid_joint_alignment_v108.json"
OUT = "runs/000108_yid_joint_alignment/"
PREVIOUS = "runs/000107_yid_gap_diagnostic/diagnostic.json"
VIEWS = ("within_cutoff", "at_individual_minimum")


def spans(query, source, bounds):
    left, right = bounds
    size = len(query)
    limit = size // 5
    minimum_width = size - limit
    sentinel = limit + 1
    hits = []
    for start in range(left, right - minimum_width + 1):
        width = min(size + limit, right - start)
        passage = source[start:start + width]
        previous = list(range(limit + 1)) + [sentinel] * (width - limit)
        for i, token in enumerate(query, 1):
            current = [sentinel] * (width + 1)
            if i <= limit:
                current[0] = i
            for j in range(max(1, i - limit), min(width, i + limit) + 1):
                current[j] = min(previous[j] + 1, current[j - 1] + 1,
                                 previous[j - 1] + (token != passage[j - 1]))
            previous = current
        hits.extend([start, start + length, previous[length]]
                    for length in range(minimum_width, len(previous))
                    if previous[length] <= limit)
    return hits


def maximum_chain(items, left, view):
    frontier = {0: (left, ())}
    for row in items:
        updated = frontier.copy()
        for count, (last, chain) in frontier.items():
            for start, end, distance in row["spans"]:
                if start < last or (view == "at_individual_minimum"
                                    and distance != row["individual_minimum"]):
                    continue
                candidate = (end, chain + ((row["ordinal"], start, end, distance),))
                if count + 1 not in updated or candidate < updated[count + 1]:
                    updated[count + 1] = candidate
        frontier = updated
    return list(frontier[max(frontier)][1])


def main():
    reg = read(REG)
    for path, expected in reg["hashes"].items():
        assert digest(path) == expected, path
    (ROOT / OUT).mkdir()
    queries, source, anchors = inputs()
    gaps = defaultdict(list)
    for previous in read(PREVIOUS):
        ordinal = previous["ordinal"]
        if ordinal in anchors:
            continue
        bounds = tuple(previous["gap_bounds"])
        found = spans(queries[ordinal - 1], source, bounds)
        minimum = previous["gap"]["distance"]
        assert bool(found) == previous["gap"]["small_edit"]
        if found:
            assert min(hit[2] for hit in found) == minimum
        gaps[bounds].append({"ordinal": ordinal, "individual_minimum": minimum, "spans": found})
    assert sum(map(len, gaps.values())) == 18
    ledger = [{"bounds": list(bounds), "rows": rows,
               "chains": {view: maximum_chain(rows, bounds[0], view) for view in VIEWS}}
              for bounds, rows in gaps.items()]
    report = {"fixed_exact_anchors": len(anchors), "original_misses": 18,
              "eligible_misses_individually": sum(bool(row["spans"])
                                                  for gap in ledger for row in gap["rows"]),
              "gaps": len(ledger), "pairing_runs": 0, "replication_panels_admitted": 0,
              "views": {}}
    for view in VIEWS:
        assigned = [match[0] for gap in ledger for match in gap["chains"][view]]
        report["views"][view] = {
            "jointly_assigned_misses": len(assigned),
            "total_with_exact_anchors": len(assigned) + len(anchors),
            "unassigned_miss_ordinals": sorted(set(range(1, 31)) - set(assigned) - set(anchors)),
        }
    write(OUT + "ledger.json", ledger)
    write(OUT + "report.json", report)
    write(OUT + "manifest.json", {"completed_at_utc": now(),
                                  "registration_sha256": digest(REG),
                                  "hashes": {OUT + p: digest(OUT + p)
                                             for p in ("ledger.json", "report.json")}})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

"""Replay E106 with overlapping regular expressions and interval scheduling."""
from bisect import bisect_right
from itertools import combinations, groupby
import json
from pathlib import Path
import re
from zipfile import ZipFile

from yid_local_intake_v104 import LEDGER, ROOT, ZIP, digest, intake, read
from yid_localization_v106 import EXTRACTED, OUT, REG


def words(text):
    return ["".join(run) for letters, run in groupby(text.casefold(), str.isalpha) if letters]


def occurrences(haystack, needle):
    return [[match.start(), match.start() + len(needle)]
            for match in re.finditer(f"(?={re.escape(needle)})", haystack)]


def main():
    reg = read(REG)
    for path, expected in reg["hashes"].items():
        assert digest(path) == expected, path
    scope = read(OUT + "scope.json")
    assert reg["registered_at_utc"] <= scope["frozen_at_utc"]
    assert scope["view"] == "whole_saved_html_text" and not scope["targets_loaded"]
    assert scope["extracted_sha256"] == digest(EXTRACTED)
    receipt, text = intake(read("data/v105/intent.json")["urls"][1])
    assert receipt == read(OUT + "intake.json") and receipt["admissible"]
    assert text == (ROOT / EXTRACTED).read_bytes().decode("utf-8")
    source = " ".join(text.split())
    tokens = words(text)
    delimited = "\0" + "\0".join(tokens) + "\0"
    positions = [match.start() for match in re.finditer("\0", delimited)]
    index = {position: ordinal for ordinal, position in enumerate(positions)}
    article = next(row for row in read(LEDGER)["articles"] if row["number"] == reg["candidate"] == 4)
    spans = [part["candidate_english_span"] for part in article["parts"] if part.get("paired_candidate")]
    with ZipFile(ROOT / ZIP) as archive:
        package = archive.read(article["member"]).decode("utf-8")
    rows = read(OUT + "matches.json")
    assert len(rows) == len(spans) == reg["target_denominator"] == 30
    unique = []
    for ordinal, (span, row) in enumerate(zip(spans, rows, strict=True), 1):
        query = package[slice(*span)]
        phrase = " ".join(query.split())
        whitespace = occurrences(source, phrase)
        query_letters = words(query)
        token_hits = None
        if len(query_letters) >= 8:
            needle = "\0" + "\0".join(query_letters) + "\0"
            token_hits = [[index[start], index[end - 1]]
                          for start, end in occurrences(delimited, needle)]
        assert row == {"ordinal": ordinal, "package_span": span, "letter_tokens": len(query_letters),
                       "whitespace_spans": whitespace, "token_spans": token_hits}
        if token_hits is not None and len(token_hits) == 1:
            unique.append((ordinal, token_hits[0]))
    ordered = sorted((end, start) for _, (start, end) in unique)
    ends = [end for end, _ in ordered]
    best = [0]
    for i, (_, start) in enumerate(ordered):
        best.append(max(best[-1], 1 + best[bisect_right(ends, start, hi=i)]))
    result = read(OUT + "report.json")
    counts = dict(
        whitespace_matched=sum(bool(row["whitespace_spans"]) for row in rows),
        whitespace_unique=sum(len(row["whitespace_spans"]) == 1 for row in rows),
        token_unique=len(unique),
        token_multiple=sum(len(row["token_spans"] or []) > 1 for row in rows),
        token_unscored=sum(row["token_spans"] is None for row in rows),
        token_missing=sum(row["token_spans"] == [] for row in rows),
        max_nonoverlapping_unique=best[-1],
        feasibility_met=best[-1] >= 22 and len(unique) >= 24,
        adjacent_unique_backtracks=sum(b[0] < a[0] for (_, a), (_, b) in zip(unique, unique[1:])),
        overlapping_unique_pairs=sum(a[0] < b[1] and b[0] < a[1]
                                     for (_, a), (_, b) in combinations(unique, 2)),
    )
    assert all(result[key] == value for key, value in counts.items())
    chosen = result["nonoverlapping_ordinals"]
    chosen_spans = [dict(unique)[i] for i in chosen]
    assert len(chosen) == best[-1]
    assert all(a[1] <= b[0] for a, b in zip(chosen_spans, chosen_spans[1:]))
    assert result["comparison_executed"] and result["target_denominator"] == 30
    assert all(result[key] == 0 for key in ("network_requests", "pairing_runs",
                                            "replication_panels_admitted",
                                            "semantic_benchmark_qualifying_works"))
    print(json.dumps({"verified": True, "queries": 30, **counts}))


if __name__ == "__main__":
    main()

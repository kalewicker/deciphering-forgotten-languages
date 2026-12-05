"""Single-run local chapter intake and fixed E103 matching."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from zipfile import ZipFile

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
REG = "experiments/yid_local_intake_v104.json"
DATA = "data/v104/"
OUT = "runs/000104_yid_local_intake/"
LEDGER = "runs/000092_yid_adapter/ledger.json"
ZIP = "data/v90/acquisition/hop_01/body.bin"


def read(path):
    return json.loads((ROOT / path).read_text())


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def write(path, value):
    with (ROOT / path).open("x") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def now():
    return datetime.now(timezone.utc).isoformat()


def words(value):
    return "".join(c if c.isalpha() else " " for c in value.casefold()).split()


def url_key(value):
    try:
        url = urlsplit(value)
        if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password:
            return None
        return url.hostname.removeprefix("www."), url.port, url.path, url.query, url.fragment
    except ValueError:
        return None


def intake(expected):
    raw = (ROOT / DATA / "chapter.html").read_bytes()
    if len(raw) > 16 * 1024 * 1024:
        return {"admissible": False, "reason": "oversize"}, None
    try:
        html = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"admissible": False, "reason": "invalid_utf8"}, None
    origins = re.findall(r"<!--\s*saved from url=\(\d+\)(\S+)\s*-->", html)
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.select("script,style,template,noscript"):
        tag.decompose()
    text = soup.get_text(" ")
    labels = " ".join(words(text))
    chapter = "flowers plants fruits and trees" in labels
    work = "secret teachings of all ages" in labels
    author = "manly p hall" in labels
    origin_matches = bool(origins) and all(url_key(u) == url_key(expected) for u in origins)
    admitted = chapter and work and (author or origin_matches) and (not origins or origin_matches)
    return {"admissible": admitted, "origins": origins, "origin_matches": origin_matches,
            "chapter_title": chapter, "work_title": work, "author_marker": author,
            "extracted_characters": len(text)}, text


def match(text, targets):
    normalized = " ".join(text.split())
    source_tokens = words(text)
    starts = defaultdict(list)
    for i, token in enumerate(source_tokens):
        starts[token].append(i)
    rows = []
    for ordinal, source_span, target in targets:
        phrase = " ".join(target.split())
        assert phrase
        whitespace = []
        pos = normalized.find(phrase)
        while pos >= 0:
            whitespace.append([pos, pos + len(phrase)])
            pos = normalized.find(phrase, pos + 1)
        query = words(target)
        token = None
        if len(query) >= 8:
            token = [[i, i + len(query)] for i in starts[query[0]]
                     if source_tokens[i:i + len(query)] == query]
        rows.append({"ordinal": ordinal, "package_span": source_span, "letter_tokens": len(query),
                     "whitespace_spans": whitespace, "token_spans": token})
    return rows


def summarize(rows):
    unique = [(row["ordinal"], row["token_spans"][0]) for row in rows if len(row["token_spans"] or []) == 1]
    chosen = []
    end = 0
    for ordinal, (left, right) in sorted(unique, key=lambda entry: (entry[1][1], entry[1][0], entry[0])):
        if left >= end:
            chosen.append(ordinal)
            end = right
    return {
        "target_denominator": len(rows),
        "whitespace_matched": sum(bool(row["whitespace_spans"]) for row in rows),
        "whitespace_unique": sum(len(row["whitespace_spans"]) == 1 for row in rows),
        "token_unique": len(unique),
        "token_multiple": sum(len(row["token_spans"] or []) > 1 for row in rows),
        "token_unscored": sum(row["token_spans"] is None for row in rows),
        "token_missing": sum(row["token_spans"] == [] for row in rows),
        "max_nonoverlapping_unique": len(chosen),
        "nonoverlapping_ordinals": chosen,
        "adjacent_unique_backtracks": sum(b[0] < a[0] for (_, a), (_, b) in zip(unique, unique[1:])),
        "overlapping_unique_pairs": sum(max(a[0], b[0]) < min(a[1], b[1])
                                        for i, (_, a) in enumerate(unique) for _, b in unique[:i]),
        "feasibility_met": len(chosen) >= 22 and len(unique) * 5 >= len(rows) * 4,
    }


def main():
    reg = read(REG)
    for path, expected in reg["hashes"].items():
        assert digest(path) == expected, path
    (ROOT / OUT).mkdir()
    selection = read("data/v103/selection.json")
    receipt, text = intake(selection["selected_url"])
    write(OUT + "intake.json", receipt)
    report = {"comparison_executed": False, "target_denominator": 30, "pairing_runs": 0,
              "replication_panels_admitted": 0, "semantic_benchmark_qualifying_works": 0,
              "network_requests": 0}
    if receipt["admissible"]:
        with (ROOT / DATA / "extracted.txt").open("x", encoding="utf-8") as handle:
            handle.write(text)
        write(OUT + "scope.json", {"view": "whole_saved_html_text", "extracted_sha256": digest(DATA + "extracted.txt"),
                                   "frozen_at_utc": now(), "targets_loaded": False})
        article = next(row for row in read(LEDGER)["articles"] if row["number"] == selection["ordinal"])
        with ZipFile(ROOT / ZIP) as archive:
            package_text = archive.read(article["member"]).decode("utf-8")
        spans = [part["candidate_english_span"] for part in article["parts"] if part.get("paired_candidate")]
        assert len(spans) == selection["target_denominator"] == 30
        rows = match(text, [(i, span, package_text[slice(*span)]) for i, span in enumerate(spans, 1)])
        write(OUT + "matches.json", rows)
        report.update(summarize(rows), comparison_executed=True)
    write(OUT + "report.json", report)
    print(json.dumps({"intake": receipt, "report": report}, indent=2))


if __name__ == "__main__":
    main()

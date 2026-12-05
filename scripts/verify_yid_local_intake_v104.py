"""Verify E104 custody, saved-page metadata, and the unexecuted comparison."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, Comment

ROOT = Path(__file__).resolve().parents[1]
DATA = "data/v104/"
OUT = "runs/000104_yid_local_intake/"


def read(path):
    return json.loads((ROOT / path).read_text())


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    reg = read("experiments/yid_local_intake_v104.json")
    for path, expected in reg["hashes"].items():
        assert sha(path) == expected, path
    custody = read(DATA + "custody.json")
    assert custody["recorded_at_utc"] <= reg["registered_at_utc"]
    for item in custody["files"]:
        assert sha(item["path"]) == item["sha256"]
        assert (ROOT / item["path"]).stat().st_size == item["bytes"]
    expected = read("data/v103/selection.json")["selected_url"]
    soup = BeautifulSoup((ROOT / DATA / "chapter.html").read_bytes().decode("utf-8"), "html.parser")
    origin, = [str(item).strip().split(")", 1)[1].strip()
               for item in soup.find_all(string=lambda x: isinstance(x, Comment))
               if str(item).strip().startswith("saved from url=(")]
    canonical = soup.select_one('link[rel~="canonical"]')["href"]
    social = soup.select_one('meta[property="og:url"]')["content"]
    assert origin == canonical == social
    assert urlsplit(origin).hostname == urlsplit(expected).hostname
    assert urlsplit(origin).path != urlsplit(expected).path
    assert soup.title.get_text(strip=True) == "Flowers, Plants, Fruits, and Trees"
    receipt = read(OUT + "intake.json")
    assert receipt["origins"] == [origin] and receipt["chapter_title"] and receipt["work_title"]
    assert not receipt["origin_matches"] and not receipt["admissible"]
    assert not (ROOT / OUT / "matches.json").exists()
    assert not (ROOT / DATA / "extracted.txt").exists()
    report = read(OUT + "report.json")
    assert not report["comparison_executed"] and report["target_denominator"] == reg["denominator"] == 30
    assert report["network_requests"] == report["pairing_runs"] == report["replication_panels_admitted"] == 0
    print(json.dumps({"verified": True, "preserved_files": len(custody["files"]),
                      "preserved_bytes": sum(item["bytes"] for item in custody["files"]),
                      "same_host": True, "origin_matches_canonical_and_og_url": True,
                      "origin_path_matches_catalog": False, "comparison_executed": False}))


if __name__ == "__main__":
    main()

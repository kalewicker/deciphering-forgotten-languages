"""Verify the registered E105 URL comparison against the saved provider return."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = "experiments/sacred_texts_route_v105.json"


def read(path):
    return json.loads((ROOT / path).read_text())


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    registration = read(REG)
    for path, expected in registration["hashes"].items():
        assert sha(path) == expected, path
    intent = read("data/v105/intent.json")
    reply = read("data/v105/provider_response.json")
    legacy, saved = intent["urls"]
    assert legacy == read("data/v103/selection.json")["selected_url"]
    assert read("runs/000104_yid_local_intake/intake.json")["origins"] == [saved]
    assert intent["registration_sha256"] == sha(REG)
    assert registration["registered_at_utc"] <= intent["started_at_utc"] <= reply["received_at_utc"]
    assert registration["provider_calls_budget"] == 1 and registration["open_budget"] == 2
    lines = reply["response"].splitlines()
    title = "Flowers, Plants, Fruits, and Trees"
    legacy_open = f'Source: open({{"ref_id":"{legacy}","lineno":0}})'
    saved_open = f'Source: open({{"ref_id":"{saved}","lineno":0}})'
    redirects = [line for line in lines if legacy_open in line
                 and f"Redirected to URL: {saved};" in line]
    assert len(redirects) == 1
    assert lines.count(f"{title} ({legacy} ; rewritten summary of {saved})") == 1
    assert lines.count(f"{title} ({saved})") == 1
    assert sum(saved_open in line for line in lines) == 1
    result = read("runs/000105_sacred_texts_route/report.json")
    assert result["outcome"] == "provider_reported_exact_redirect"
    assert result["candidate"] == registration["candidate"] == 4
    assert result["target_denominator"] == registration["target_denominator"] == 30
    assert (result["provider_calls"], result["provider_opens"]) == (1, 2)
    assert result["provider_response_sha256"] == sha("data/v105/provider_response.json")
    assert result["route_link_criterion_met"] is True
    assert result["edition_wording_equivalence_verified"] is False
    assert result["localization_executed"] is False and result["pairing_runs"] == 0
    print(json.dumps({"verified": True, "exact_provider_reported_redirect": True,
                      "direct_new_path_open": True, "target_denominator": 30}))


if __name__ == "__main__":
    main()

"""Tests for the Prompt 08 static research index and honest statistics (0.1.0)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from uRoot.data_hub.site_index import (
    CATEGORIES,
    SITE_INDEX_SCHEMA,
    SITE_STATS_SCHEMA,
    build_site_index,
    check_site_index,
    normalize_zh,
)
from uRoot.frontmatter import load_yaml

ROOT = SCRIPTS.parent


def test_zh_normalization_supports_hans_hant_matching():
    assert normalize_zh("福建泉州府同安縣") == normalize_zh("福建泉州府同安县")
    assert normalize_zh("家譜 · 侨批") == normalize_zh("家谱 · 侨批")


def test_site_index_is_built_only_from_public_or_documentation_assets():
    index, stats = build_site_index(ROOT)
    assert index["schema"] == SITE_INDEX_SCHEMA
    assert stats["schema"] == SITE_STATS_SCHEMA
    items = index["items"]
    assert len(items) == stats["counts"]["indexed_items"]
    assert set(index["categories"]) == set(CATEGORIES)
    ids = {(i["category"], i["id"]) for i in items}
    assert len(ids) == len(items), "duplicate entries must not exist"

    # No private vault, living-person, or raw-genotype paths and no secrets.
    forbidden = ("private-family-vault", "vault/", ".vcf", ".bam", ".cram", ".fastq", "api_key=", "sk-")
    blob = json.dumps(index, ensure_ascii=False).lower()
    for token in forbidden:
        assert token not in blob, f"forbidden token in index: {token}"

    for item in items:
        assert item["match_basis"], item["id"]
        assert item["search_terms"], item["id"]
        assert item["authorization_status"], item["id"]
        if item["category"] == "synthetic_fixture":
            assert item["synthetic"] is True
            assert item["verification_status"] == "synthetic_not_real"
        else:
            assert item["synthetic"] is False


def test_stats_are_real_and_recomputable():
    _, stats = build_site_index(ROOT)
    c = stats["counts"]
    sources = load_yaml(ROOT / "data/registry/sources.yml")
    datasets = load_yaml(ROOT / "data/catalog/datasets.yml")
    topics = load_yaml(ROOT / "data/catalog/topics/index.json")
    seeds = load_yaml(ROOT / "data/public/literature-seeds.json")
    checksums = load_yaml(ROOT / "data/manifests/checksums.json")

    assert c["sources"] == len(sources["sources"]) == 29
    assert c["datasets"] == len(datasets["datasets"]) == 5
    assert c["datasets_public_allowed"] == 2
    assert c["topics"] == len(topics["topics"]) == 14
    assert c["seed_literature_records"] == len(seeds["records"]) == 6
    assert c["checksum_files"] == len(checksums["files"]) == 8
    assert c["archive_guides"] == 45
    assert c["reference_docs"] == 13
    assert c["literature_topics"] == 14
    assert c["literature_collections"] == 12
    assert c["synthetic_fixture_files"] == 6
    assert c["synthetic_fixture_records"] == 6
    assert c["hint_table_entries"] == c["era_year_entries"] + c["romanization_groups"] + c["historical_place_entries"] == 82
    assert c["surname_profiles"] == 20
    assert c["surname_origin_claims"] == 60
    assert c["indexed_by_category"]["surname"] == 20
    assert c["clan_records"] == 10
    assert c["clan_branches"] == 10
    assert c["indexed_by_category"]["clan"] == 10
    assert c["jiapu_catalogs"] == 10
    assert c["jiapu_editions"] == 10
    assert c["jiapu_volumes"] == 10
    assert c["indexed_by_category"]["jiapu"] == 10
    assert c["migration_events"] == 10
    assert c["historical_places"] == 23
    assert c["indexed_by_category"]["migration_event"] == 10
    assert c["indexed_by_category"]["historical_place"] == 23
    assert c["indexed_items"] == 315
    assert c["ytree_nodes"] == 16
    assert c["ytree_branches"] == 16
    assert c["indexed_by_category"]["ytree"] == 16
    assert c["real_external_dataset_records"] == 0, "no real external dataset may be claimed as ingested"
    assert stats["honesty_notes"]
    assert stats["definitions"]["real_external_dataset_records"]


def test_match_vocab_is_search_only_and_grounded():
    index, _ = build_site_index(ROOT)
    vocab = index["match_vocab"]
    assert "不作为身份认定" in vocab["notice"]
    assert vocab["zh_trad_to_simple"]["縣"] == "县"
    assert len(vocab["romanization_groups"]) == 25
    assert len(vocab["historical_place_aliases"]) == 23
    assert all(p["requires_verification"] is True for p in vocab["historical_place_aliases"])
    sample = vocab["romanization_groups"][0]
    assert sample["han"] == "陈" and sample["traditional"] == "陳"
    assert any(h.get("caution") for h in sample["hints"])


def test_committed_site_index_matches_generator():
    index_path = ROOT / "docs/data/research-index.json"
    stats_path = ROOT / "docs/data/research-stats.json"
    assert index_path.exists() and stats_path.exists(), "run scripts/site-index-build"
    assert check_site_index(ROOT) == []
    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    assert stats["counts"]["real_external_dataset_records"] == 0

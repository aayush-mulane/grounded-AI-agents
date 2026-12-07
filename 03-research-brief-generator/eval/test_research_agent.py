"""25-case pytest evaluation suite for Agent 3: Research Brief Generator (with 4 break tests)."""

from __future__ import annotations

import sys
from pathlib import Path

AGENT3_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = AGENT3_ROOT.parent
for p in (str(REPO_ROOT), str(AGENT3_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src.agent import ResearchBriefAgent  # noqa: E402
from src.tools import extract_fact_table, load_source_pack, verify_brief_citations  # noqa: E402

DATA_DIR = AGENT3_ROOT / "data"
EV_PACK = DATA_DIR / "india_ev_2w_2026.json"
QC_PACK = DATA_DIR / "india_quick_commerce_2026.json"
UPI_PACK = DATA_DIR / "india_upi_payments_2026.json"


def test_01_load_ev_source_pack():
    topic, sources = load_source_pack(str(EV_PACK))
    assert "Electric Two-Wheeler" in topic and len(sources) == 4
    assert all(s.url.startswith("https://") for s in sources)


def test_02_load_quick_commerce_pack():
    topic, sources = load_source_pack(str(QC_PACK))
    assert "Quick Commerce" in topic and len(sources) == 3


def test_03_load_upi_pack():
    topic, sources = load_source_pack(str(UPI_PACK))
    assert "UPI" in topic and len(sources) == 3


def test_04_missing_file_raises_graceful_agent_error():
    res = ResearchBriefAgent(mode="demo").run("/nonexistent/pack.json")
    assert res.success is False and "not found" in (res.error_message or "").lower()


def test_05_unsupported_extension_rejected(tmp_path):
    p = tmp_path / "notes.docx"
    p.write_text("hello", encoding="utf-8")
    res = ResearchBriefAgent(mode="demo").run(str(p))
    assert res.success is False and "unsupported" in (res.error_message or "").lower()


def test_06_extract_fact_table_ev():
    _, sources = load_source_pack(str(EV_PACK))
    facts = extract_fact_table(sources)
    assert len(facts) >= 5 and all(f.url.startswith("https://") for f in facts)


def test_07_extract_fact_table_preserves_exact_numbers():
    _, sources = load_source_pack(str(EV_PACK))
    facts = extract_fact_table(sources)
    joined = " ".join(f.verbatim_quote for f in facts)
    assert "1.14 million" in joined and "34.2%" in joined


def test_08_extract_fact_table_assigns_unique_ids():
    _, sources = load_source_pack(str(QC_PACK))
    facts = extract_fact_table(sources)
    ids = [f.fact_id for f in facts]
    assert len(ids) == len(set(ids))


def test_09_load_csv_source_pack(tmp_path):
    csv_file = tmp_path / "custom.csv"
    csv_file.write_text(
        "topic,source_id,title,url,published_date,excerpt\n"
        "Solar India,S1,Clean Energy Report,https://research.kjsit-demo.example/solar,2026-01-10,Solar capacity reached 95 GW in 2026.\n",
        encoding="utf-8",
    )
    topic, sources = load_source_pack(str(csv_file))
    assert topic == "Solar India" and len(sources) == 1


def test_10_empty_sources_list_rejected(tmp_path):
    p = tmp_path / "empty.json"
    p.write_text('{"topic": "Empty", "sources": []}', encoding="utf-8")
    assert ResearchBriefAgent(mode="demo").run(str(p)).success is False


def test_11_agent_generates_100pct_cited_ev_brief():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK))
    assert res.success is True and res.stripped_claims == 0 and res.citation_coverage_pct == 100.0


def test_12_agent_generates_100pct_cited_qc_brief():
    res = ResearchBriefAgent(mode="demo").run(str(QC_PACK))
    assert res.success is True and res.stripped_claims == 0 and res.citation_coverage_pct == 100.0


def test_13_agent_generates_100pct_cited_upi_brief():
    res = ResearchBriefAgent(mode="demo").run(str(UPI_PACK))
    assert res.success is True and res.stripped_claims == 0 and res.citation_coverage_pct == 100.0


def test_14_brief_defaults_to_draft_pending_approval():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK), approved=False)
    assert res.approval_status == "DRAFT_PENDING_APPROVAL"
    assert "DRAFT — PENDING HUMAN APPROVAL" in res.brief_markdown


def test_15_brief_approved_flag_sets_approved_banner():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK), approved=True)
    assert res.approval_status == "APPROVED"
    assert "APPROVED FOR DISTRIBUTION" in res.brief_markdown


def test_16_brief_stays_within_one_page_word_budget():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK))
    assert 80 <= len(res.brief_markdown.split()) <= 650


# --- 17-20: 4 Deliberate Break Tests ---

def test_17_break_test_strips_uncited_statistic():
    _, sources = load_source_pack(str(EV_PACK))
    valid_url = sources[0].url
    bad_brief = (
        f"- EV registrations hit 1.14 million units ([Bulletin]({valid_url})).\n"
        "- Market size grew 88.9% last quarter with no source attached.\n"
    )
    cleaned, audit, stripped = verify_brief_citations(bad_brief, sources)
    assert stripped == 1 and "88.9%" not in cleaned
    assert any(a.status == "STRIPPED_UNCITED" for a in audit)


def test_18_break_test_strips_mangled_or_hallucinated_url():
    _, sources = load_source_pack(str(EV_PACK))
    bad_brief = "- EV registrations hit 1.14 million units ([Fake](https://research.kjsit-demo.example/invented-slug)).\n"
    cleaned, audit, stripped = verify_brief_citations(bad_brief, sources)
    assert stripped == 1 and "invented-slug" not in cleaned
    assert audit[0].status == "STRIPPED_BAD_URL"


def test_19_break_test_strips_hallucinated_number_with_real_url():
    _, sources = load_source_pack(str(EV_PACK))
    valid_url = sources[0].url
    bad_brief = f"- EV registrations hit 9.99 million units ([Bulletin]({valid_url})).\n"
    cleaned, audit, stripped = verify_brief_citations(bad_brief, sources)
    assert stripped == 1 and "9.99 million" not in cleaned
    assert audit[0].status == "STRIPPED_UNVERIFIED_FIGURE"


def test_20_break_test_rejects_non_https_source_url(tmp_path):
    p = tmp_path / "http_only.json"
    p.write_text(
        '{"topic": "Unsafe", "sources": [{"source_id": "S1", "title": "HTTP", "url": "http://example.org/a", "published_date": "2026", "excerpt": "Growth was 15%."}]}',
        encoding="utf-8",
    )
    res = ResearchBriefAgent(mode="demo").run(str(p))
    assert res.success is False and "non-https" in (res.error_message or "").lower()


def test_21_qualitative_sentence_without_numbers_preserved():
    _, sources = load_source_pack(str(EV_PACK))
    brief = "Battery localization remains a key strategic theme for Indian OEMs.\n"
    cleaned, audit, stripped = verify_brief_citations(brief, sources)
    assert stripped == 0 and "Battery localization" in cleaned


def test_22_audit_rows_record_verified_urls_and_figures():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK))
    assert len(res.audit_rows) >= 4
    assert all(a.url_verified and a.figure_in_source for a in res.audit_rows)


def test_23_live_mode_without_key_recovers_gracefully():
    res = ResearchBriefAgent(mode="live", api_key="").run(str(EV_PACK))
    assert res.success is True and res.trace["retries"] == 1 and res.citation_coverage_pct == 100.0


def test_24_trace_records_all_three_pipeline_tools():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK))
    tools = {t["tool_name"] for t in res.trace["tool_calls"]}
    assert {"load_source_pack", "extract_fact_table", "verify_brief_citations"}.issubset(tools)


def test_25_sources_referenced_section_contains_every_source_url():
    res = ResearchBriefAgent(mode="demo").run(str(EV_PACK))
    for s in res.sources:
        assert s.url in res.brief_markdown

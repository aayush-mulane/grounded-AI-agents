"""Generate 3 curated market source packs + 2 untouched synthetic user test files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
USER_DIR = DATA_DIR / "user_test_files"
USER_DIR.mkdir(parents=True, exist_ok=True)


def generate_all() -> None:
    # 1. Built-in Pack 1: India EV Two-Wheeler Market (2025-2026)
    ev_pack = {
        "topic": "India Electric Two-Wheeler Market (2025-2026)",
        "sources": [
            {
                "source_id": "S1",
                "title": "India Mobility EV Registration Bulletin",
                "url": "https://research.kjsit-demo.example/ev-registrations-fy25",
                "published_date": "2026-01-15",
                "excerpt": "Electric two-wheeler retail registrations in India crossed 1.14 million units in FY25, accounting for 6.1% of total two-wheeler sales. Urban metros contributed 58% of total demand.",
            },
            {
                "source_id": "S2",
                "title": "Clean Transport Battery Cost Brief",
                "url": "https://research.kjsit-demo.example/ev-battery-costs-2026",
                "published_date": "2026-02-10",
                "excerpt": "Battery pack costs declined by 18.5% year-on-year, lowering average entry-level electric scooter prices to INR 94,000. Total public charging stations reached 25,200 nationwide.",
            },
            {
                "source_id": "S3",
                "title": "Auto & Fleet Electrification Outlook",
                "url": "https://research.kjsit-demo.example/ev-cagr-outlook-2030",
                "published_date": "2026-03-05",
                "excerpt": "India's electric two-wheeler segment is projected to grow at a 34.2% CAGR through 2030, driven by fleet electrification and last-mile delivery adoption.",
            },
            {
                "source_id": "S4",
                "title": "EV Demand Incentive Policy Summary",
                "url": "https://research.kjsit-demo.example/ev-incentive-outlay-2026",
                "published_date": "2025-11-20",
                "excerpt": "The national EV outlay of INR 10,900 crore allocates INR 1,772 crore specifically for electric two-wheeler demand incentives covering 2.47 million vehicles.",
            },
        ],
    }
    (DATA_DIR / "india_ev_2w_2026.json").write_text(json.dumps(ev_pack, indent=2), encoding="utf-8")

    # 2. Built-in Pack 2: India Quick Commerce Market (2025-2026)
    qc_pack = {
        "topic": "India Quick Commerce Market (2025-2026)",
        "sources": [
            {
                "source_id": "S1",
                "title": "India Retail & Quick Commerce Snapshot",
                "url": "https://research.kjsit-demo.example/quick-commerce-gov-fy25",
                "published_date": "2026-01-22",
                "excerpt": "India's quick commerce gross order value reached USD 5.5 billion in FY25, expanding 74% year-on-year across top 30 cities.",
            },
            {
                "source_id": "S2",
                "title": "Dark-Store Unit Economics Benchmark",
                "url": "https://research.kjsit-demo.example/quick-commerce-darkstores-2026",
                "published_date": "2026-02-18",
                "excerpt": "Average order value stabilized at INR 540 while dark-store counts surpassed 2,850 across leading platforms. Non-grocery categories now contribute 28% of basket value.",
            },
            {
                "source_id": "S3",
                "title": "Urban Instant Delivery Consumer Pulse",
                "url": "https://research.kjsit-demo.example/instant-delivery-metros-2026",
                "published_date": "2026-03-01",
                "excerpt": "Instant 10-to-15 minute delivery orders represent 39% of online grocery spend in Tier-1 Indian metros, with repeat purchase frequency averaging 6.4 orders per month.",
            },
        ],
    }
    (DATA_DIR / "india_quick_commerce_2026.json").write_text(json.dumps(qc_pack, indent=2), encoding="utf-8")

    # 3. Built-in Pack 3: India UPI & Digital Payments (2025-2026)
    upi_pack = {
        "topic": "India UPI & Digital Payments Ecosystem (2025-2026)",
        "sources": [
            {
                "source_id": "S1",
                "title": "Retail Digital Payments Volume Report",
                "url": "https://research.kjsit-demo.example/upi-monthly-volume-2026",
                "published_date": "2026-02-28",
                "excerpt": "UPI processed 16.9 billion monthly transactions worth INR 23.4 lakh crore in January 2026, representing 83% of India's retail digital payment volume.",
            },
            {
                "source_id": "S2",
                "title": "Merchant QR & P2M Growth Review",
                "url": "https://research.kjsit-demo.example/upi-merchant-growth-2026",
                "published_date": "2026-01-30",
                "excerpt": "Person-to-merchant transactions grew 46% year-on-year, with average merchant ticket size at INR 645 across 61 million active QR terminals.",
            },
            {
                "source_id": "S3",
                "title": "Cross-Border Instant Payments Update",
                "url": "https://research.kjsit-demo.example/upi-cross-border-2026",
                "published_date": "2026-02-12",
                "excerpt": "UPI merchant acceptance is live across 7 international markets, cutting cross-border remittance settlement costs by 42% compared to legacy wire transfers.",
            },
        ],
    }
    (DATA_DIR / "india_upi_payments_2026.json").write_text(json.dumps(upi_pack, indent=2), encoding="utf-8")

    # 4. Untouched User Test File 1 (.json) — NOT tested by us!
    user_json = {
        "topic": "India Enterprise AI SaaS Adoption (2026)",
        "sources": [
            {
                "source_id": "U1",
                "title": "Enterprise AI Readiness Index",
                "url": "https://research.kjsit-demo.example/ai-saas-spending-2026",
                "published_date": "2026-02-05",
                "excerpt": "Enterprise AI SaaS spending in India reached USD 2.8 billion in FY26, with 64% of mid-market IT firms piloting agentic workflows.",
            },
            {
                "source_id": "U2",
                "title": "Compute & Startup Ecosystem Note",
                "url": "https://research.kjsit-demo.example/ai-compute-startups-2026",
                "published_date": "2026-01-18",
                "excerpt": "Subsidized GPU compute access lowered startup inference costs by 31%, supporting over 1,450 registered AI startups.",
            },
            {
                "source_id": "U3",
                "title": "Vertical AI SaaS Retention Benchmark",
                "url": "https://research.kjsit-demo.example/vertical-saas-ndr-2026",
                "published_date": "2026-03-02",
                "excerpt": "Indian vertical AI SaaS companies reported a median net dollar retention of 114% and cut customer support resolution time by 38%.",
            },
        ],
    }
    (USER_DIR / "my_test_ai_saas_sources.json").write_text(json.dumps(user_json, indent=2), encoding="utf-8")

    # 5. Untouched User Test File 2 (.csv) — NOT tested by us!
    csv_rows = [
        {
            "topic": "India Digital Lending & Credit (2026)",
            "source_id": "C1",
            "title": "Regulated Digital Lending Report",
            "url": "https://research.kjsit-demo.example/digital-lending-fy25",
            "published_date": "2026-01-25",
            "excerpt": "Regulated digital personal loan disbursements crossed INR 1.48 lakh crore in FY25, with 92% of new-to-credit borrowers onboarded via e-KYC.",
        },
        {
            "topic": "India Digital Lending & Credit (2026)",
            "source_id": "C2",
            "title": "Fintech Credit Quality Quarterly",
            "url": "https://research.kjsit-demo.example/fintech-delinquency-2026",
            "published_date": "2026-02-20",
            "excerpt": "Average digital loan ticket size stood at INR 18,200, while 90-day delinquency rates improved by 1.3% following account-aggregator underwriting.",
        },
    ]
    with (USER_DIR / "my_test_fintech_sources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["topic", "source_id", "title", "url", "published_date", "excerpt"])
        w.writeheader()
        w.writerows(csv_rows)

    print("Generated 3 built-in market source packs + 2 untouched user test files.")


if __name__ == "__main__":
    generate_all()

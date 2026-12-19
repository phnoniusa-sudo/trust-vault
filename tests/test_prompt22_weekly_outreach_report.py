"""Prompt 22 acceptance tests — 2-page English weekly outreach report PDF."""
from backend.weekly_outreach_report import generate_weekly_outreach_pdf


def test_weekly_outreach_report_generates_two_page_english_pdf(tmp_path):
    sample_12 = [
        {
            "id": f"W1-{i:02d}",
            "segment": "Custodian CISO",
            "status": "delivered",
            "opened": i <= 7,
            "replied": i <= 3,
            "booked": i == 1,
        }
        for i in range(1, 13)
    ]
    out_pdf = tmp_path / "weekly_outreach_report.pdf"
    res = generate_weekly_outreach_pdf(sample_12, out_pdf)

    assert out_pdf.exists()
    assert out_pdf.read_bytes().startswith(b"%PDF-")
    assert res["page_count"] == 2
    assert res["total_sends"] == 12

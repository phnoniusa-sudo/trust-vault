"""Prompt 49 acceptance tests — simulated expired MoonPay license triggers local vendor-review issue."""
from backend.onramp_vendor_check import parse_baseline_vendors, run_quarterly_vendor_review


def test_simulated_expired_moonpay_license_triggers_vendor_review_issue(tmp_path):
    baseline = parse_baseline_vendors()
    for v in ("Brevo", "Fly.io", "Stripe", "MoonPay", "MaxMind"):
        assert v in baseline

    observed = dict(baseline)
    observed["MoonPay"] = "expired_license"
    out = tmp_path / "vendor_review_issue.json"
    issue = run_quarterly_vendor_review(observed, out, remote_github_create=False)

    assert issue is not None
    assert out.exists()
    assert "vendor-review" in issue["labels"]
    assert len(issue["drifts"]) == 1
    assert issue["drifts"][0]["vendor"] == "MoonPay"
    assert issue["drifts"][0]["observed"] == "expired_license"

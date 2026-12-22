"""Smoke-test the Flask UI and the JSON endpoint used for live updates.

Usage:
    python -m src.verify_web
"""

from __future__ import annotations

import json

from .webapp import app

EXPECTED = {
    "EE01": ("2.000", "-2.000", "11.000"),
    "EE02": ("2.000", "-2.000", "9.000"),
    "EE03": ("4.127", "-1.127", "6.746"),
    "EE04": ("12.500", "1.000", "8.750"),
    "EE05": ("2.000", "-2.000", "9.000"),
    "EE06": ("11.266", "0.747", "7.114"),
    "EE07": ("4.000", "4.000", "7.000"),
    "EE08": ("2.000", "4.000", "10.000"),
    "EE09": ("4.000", "4.000", "4.000"),
}


def main() -> int:
    client = app.test_client()
    failures = 0

    def check(label: str, condition: bool, detail: str = "") -> None:
        nonlocal failures
        if not condition:
            failures += 1
        print(f"{'PASS' if condition else 'FAIL'}  {label}" + (f"  ({detail})" if detail else ""))

    page = client.get("/")
    check("GET / returns the web UI", page.status_code == 200 and b"FET Bias" in page.data)
    health = client.get("/health").get_json()
    check("/health reports 9 cases", health and health.get("cases") == 9)
    for asset in ("/static/style.css", "/static/app.js"):
        check(f"GET {asset}", client.get(asset).status_code == 200)

    for case_id, (idq, vgsq, vdsq) in EXPECTED.items():
        response = client.get(f"/api/solve?case={case_id}")
        payload = response.get_json()
        html = payload.get("html", "")
        ok = (
            response.status_code == 200
            and payload.get("ok") is True
            and idq in html
            and vgsq in html
            and vdsq in html
            and html.count("<svg") == 4
            and "nan" not in html.lower()
            and 'width="-' not in html
        )
        check(f"API {case_id} returns Q-point + 4 SVGs", ok, f"{idq} mA / {vgsq} V / {vdsq} V")

    cutoff = client.get("/api/solve?case=EE07&vg=1").get_json()
    check(
        "EE07 VG=1 reports CUTOFF + warning",
        cutoff.get("ok") is True and "CUTOFF" in cutoff.get("html", "") and "cut off" in cutoff.get("html", ""),
    )
    ohmic = client.get("/api/solve?case=EE02&vdd=6").get_json()
    check(
        "EE02 VDD=6 reports OHMIC + warning",
        ohmic.get("ok") is True and "OHMIC" in ohmic.get("html", "") and "NOT valid" in ohmic.get("html", ""),
    )
    invalid = client.get("/api/solve?case=EE01&vg=1").get_json()
    check(
        "JFET fixed VG=+1 is rejected (ER-02)",
        invalid.get("ok") is False and "forward-biased" in invalid.get("error", ""),
    )

    print(f"\nSummary: {'ALL WEB CHECKS PASS' if failures == 0 else str(failures) + ' FAILURE(S)'}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

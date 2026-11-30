import json

from conftest import to_hex

CLAIM = "claim-2026-11"
URL = "https://status.vendor.example.com/november"
REQUIRED = 9990  # 99.90%
DAYS = 30
TOTAL = DAYS * 1440  # 43200 minutes
START = "2026-11-01"
END = "2026-11-30"

BODY = (
    "November service report. Billing period: 2026-11-01 to 2026-11-30 "
    "(30 days, 43,200 minutes). "
    "Outage on 2026-11-07 lasted 86 minutes (database failover). "
    "All other days were available. Contact: ops@vendor.example.com."
)


def _mock(vm, body=BODY, finding=None):
    vm.mock_web(r".*status\.vendor\.example\.com/november.*", {"status": 200, "body": body})
    if finding is not None:
        vm.mock_llm(r".*SERVICE STATUS SCREEN.*", json.dumps(finding))


def _finding(
    downtime=0,
    consistency="consistent",
    summary="One outage window.",
    coverage_start=START,
    coverage_end=END,
):
    return {
        "coverage_start": coverage_start,
        "coverage_end": coverage_end,
        "downtime_minutes": downtime,
        "consistency": consistency,
        "summary": summary,
    }


def _claim(
    contract,
    vm,
    publisher,
    required=REQUIRED,
    period_start=START,
    period_end=END,
):
    vm.sender = publisher
    contract.register_claim(
        CLAIM, "Vendor Inc", URL, required, period_start, period_end
    )


def test_met_sla_owes_no_credit(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=0))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["state"] == 1
    assert result["decision"] == 1
    assert result["uptime_bps"] == 10000
    assert result["credit_bps"] == 0
    assert contract.is_credit_owed(CLAIM) is False


def test_small_shortfall_pays_tier_one(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=86))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["uptime_bps"] == 9980
    assert result["decision"] == 2
    assert result["credit_bps"] == 1000
    assert result["period_start"] == START
    assert result["period_end"] == END
    assert result["coverage_start"] == START
    assert result["coverage_end"] == END
    assert result["coverage_status"] == 1
    assert contract.is_credit_owed(CLAIM) is True


def test_one_more_minute_crosses_into_tier_two(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=87))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["uptime_bps"] == 9979
    assert result["decision"] == 3
    assert result["credit_bps"] == 2500


def test_mid_shortfall_stays_in_tier_two(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=216))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["uptime_bps"] == 9950
    assert result["decision"] == 3
    assert result["credit_bps"] == 2500


def test_major_outage_pays_tier_three(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=600))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 4
    assert result["credit_bps"] == 5000
    assert result["downtime_minutes"] == 600


def test_unreadable_status_page_needs_review(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    direct_vm.mock_web(r".*status\.vendor\.example\.com.*", {"status": 500, "body": ""})

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 5
    assert result["credit_bps"] == 0
    assert result["consistency"] == "insufficient"


def test_conflicting_report_needs_review(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=120, consistency="conflicting"))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 5
    assert result["consistency"] == "conflicting"


def test_downtime_longer_than_period_needs_review(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(direct_vm, finding=_finding(downtime=TOTAL + 1))

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 5
    assert result["credit_bps"] == 0


def test_fail_closed_leader_requires_the_sentinel(direct_deploy):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")

    assert contract._is_fail_closed(
        {
            "downtime_minutes": 10 ** 9,
            "consistency": "insufficient",
            "coverage_start": "",
            "coverage_end": "",
        }
    ) is True
    assert contract._is_fail_closed(
        {
            "downtime_minutes": 0,
            "consistency": "insufficient",
            "coverage_start": "",
            "coverage_end": "",
        }
    ) is False
    assert contract._is_fail_closed(
        {
            "downtime_minutes": 10 ** 9,
            "consistency": "consistent",
            "coverage_start": "",
            "coverage_end": "",
        }
    ) is False
    assert contract._is_fail_closed(
        {
            "downtime_minutes": 10 ** 9,
            "consistency": "insufficient",
            "coverage_start": START,
            "coverage_end": END,
        }
    ) is False
    assert contract._is_fail_closed("garbage") is False


def test_mismatched_report_coverage_needs_review(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(
        direct_vm,
        finding=_finding(
            downtime=86,
            coverage_start="2026-10-01",
            coverage_end="2026-10-31",
        ),
    )

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 5
    assert result["credit_bps"] == 0
    assert result["coverage_status"] == 2
    assert result["coverage_start"] == "2026-10-01"
    assert result["coverage_end"] == "2026-10-31"


def test_unknown_report_coverage_needs_review(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(
        direct_vm,
        finding=_finding(
            downtime=86,
            coverage_start="",
            coverage_end="",
        ),
    )

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 5
    assert result["credit_bps"] == 0
    assert result["coverage_status"] == 0


def test_partial_coverage_is_unknown(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    _mock(
        direct_vm,
        finding=_finding(
            downtime=86,
            coverage_start=START,
            coverage_end="",
        ),
    )

    contract.assess(CLAIM)

    result = contract.get_claim(CLAIM)
    assert result["decision"] == 5
    assert result["coverage_status"] == 0


def test_duplicate_claim_is_rejected(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    direct_vm.sender = direct_bob
    try:
        contract.register_claim(CLAIM, "Other Vendor", URL, REQUIRED, DAYS)
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_invalid_period_is_rejected(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    direct_vm.sender = direct_alice
    try:
        contract.register_claim(
            CLAIM, "Vendor Inc", URL, REQUIRED, "2026-11-30", "2026-11-01"
        )
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_invalid_calendar_date_is_rejected(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    direct_vm.sender = direct_alice
    for start, end in (
        ("2026-02-30", "2026-03-01"),
        ("2026-13-01", "2026-13-02"),
        ("not-a-date", "2026-11-30"),
    ):
        try:
            contract.register_claim(CLAIM, "Vendor Inc", URL, REQUIRED, start, end)
            raised = False
        except Exception:
            raised = True
        assert raised is True


def test_period_days_are_derived_from_the_interval(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(
        contract,
        direct_vm,
        direct_alice,
        period_start="2028-02-01",
        period_end="2028-02-29",
    )

    result = contract.get_claim(CLAIM)
    assert result["period_days"] == 29
    assert result["period_start"] == "2028-02-01"
    assert result["period_end"] == "2028-02-29"


def test_only_publisher_can_withdraw(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    _claim(contract, direct_vm, direct_alice)
    direct_vm.sender = direct_bob
    try:
        contract.withdraw(CLAIM)
        raised = False
    except Exception:
        raised = True
    assert raised is True


def test_policy_schedule_is_stable(direct_deploy):
    contract = direct_deploy("contracts/sla_credit_adjudicator.py")
    p = contract.policy()
    assert p["policy_version"] == "sla-credit-v1"
    assert p["bps"] == 10000
    assert p["tier_1_shortfall_bps"] == 10
    assert p["tier_2_shortfall_bps"] == 50
    assert p["tier_1_credit_bps"] == 1000
    assert p["tier_2_credit_bps"] == 2500
    assert p["tier_3_credit_bps"] == 5000
    assert p["no_credit"] == 1
    assert p["review_required"] == 5
    assert p["coverage_unknown"] == 0
    assert p["coverage_matched"] == 1
    assert p["coverage_mismatched"] == 2

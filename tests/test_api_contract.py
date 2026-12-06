"""
The iOS app decodes `GET /incidents` with its own Swift models. Its unit tests decode
ios/TritonCompanionTests/Fixtures/incidents.json, which is generated from the real
serializer here. If the API's shape changes, this test fails until the fixture (and the
app) are updated:

    UPDATE_FIXTURES=1 pytest tests/test_api_contract.py
"""

import json
import os
from pathlib import Path

from app.agent.triage_agent import RemediationProposal, TriageResult
from app.db.models import ActionStatus
from app.services import list_incidents, record_triage

FIXTURE = Path(__file__).resolve().parent.parent / "ios" / "TritonCompanionTests" / "Fixtures" / "incidents.json"


def _sample_incidents() -> list[dict]:
    restart = TriageResult(
        diagnosis="Worker lost its queue connection during a failover; the queue is healthy again.",
        proposal=RemediationProposal(
            action="restart_pod", target="orders-worker-7d9f8-x2kqp", reason="Transient dependency failure."
        ),
        status=ActionStatus.PENDING_APPROVAL,
        tool_trace=[
            {"tool": "describe_pod", "input": {}, "ok": True, "duration_ms": 31},
            {"tool": "get_pod_logs", "input": {"previous": True}, "ok": True, "duration_ms": 40},
            {"tool": "(invalid tool call)", "input": {}, "ok": False, "error": "Failed to parse tool call arguments"},
        ],
        iterations=4,
        duration_ms=2400,
        prompt_tokens=4200,
        completion_tokens=600,
        model="openai/gpt-oss-120b",
    )
    manual = TriageResult(
        diagnosis="OOMKilled: the 50Mi memory limit is below what the process needs.",
        proposal=RemediationProposal(
            action="manual_intervention", target="api-5cc59-lzfzl", reason="Raise the memory limit."
        ),
        status=ActionStatus.MANUAL_INTERVENTION,
        tool_trace=[{"tool": "get_pod_events", "input": {}, "ok": True, "duration_ms": 27}],
    )
    record_triage(
        {
            "name": "orders-worker-7d9f8-x2kqp",
            "namespace": "shop",
            "workload": "ReplicaSet/orders-worker-7d9f8",
            "issues": ["waiting_reason:CrashLoopBackOff", "high_restart_count:4"],
        },
        restart,
    )
    record_triage(
        {
            "name": "api-5cc59-lzfzl",
            "namespace": "shop",
            "workload": "ReplicaSet/api-5cc59",
            "issues": ["last_terminated:OOMKilled"],
        },
        manual,
    )
    return list_incidents()


def test_ios_fixture_matches_the_api():
    incidents = _sample_incidents()
    if os.environ.get("UPDATE_FIXTURES"):
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(json.dumps(incidents, indent=2) + "\n", encoding="utf-8")

    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert [sorted(i) for i in fixture] == [sorted(i) for i in incidents], (
        "GET /incidents changed shape; regenerate the iOS fixture with UPDATE_FIXTURES=1 and update the Swift models"
    )
    trace_keys = {k for i in incidents for t in i["tool_trace"] for k in t}
    assert trace_keys <= {"tool", "input", "ok", "error", "duration_ms"}

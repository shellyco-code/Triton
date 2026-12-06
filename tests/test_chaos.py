import time

from app.chaos import break_stuff


def test_apply_fills_in_the_failover_deadline(monkeypatch):
    sent = {}
    monkeypatch.setattr(break_stuff, "_kubectl", lambda *args, stdin=None: sent.update(stdin=stdin))

    before = int(time.time())
    break_stuff.apply(["flaky"])

    manifest = sent["stdin"]
    assert "__FAILOVER_UNTIL__" not in manifest
    deadline = int(manifest.split('name: FAILOVER_UNTIL, value: "')[1].split('"')[0])
    window = break_stuff.FLAKY_FAILOVER_SECONDS
    assert before + window <= deadline <= int(time.time()) + window


def test_every_scenario_is_a_deployment_in_the_chaos_namespace():
    for name, manifest in break_stuff.SCENARIOS.items():
        assert "kind: Deployment" in manifest, name
        assert f"namespace: {break_stuff.NAMESPACE}" in manifest, name

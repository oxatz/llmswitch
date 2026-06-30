from llmswitch import Router


def test_first_provider_wins():
    r = Router().register("a", lambda p: "A:" + p).register("b", lambda p: "B")
    res = r.complete("hi")
    assert res.text == "A:hi"
    assert res.provider == "a"
    assert len(res.attempts) == 1


def test_falls_back_on_failure():
    def boom(p):
        raise RuntimeError("down")
    r = Router().register("a", boom, priority=1).register("b", lambda p: "ok", priority=2)
    res = r.complete("x")
    assert res.ok
    assert res.provider == "b"
    assert res.attempts[0].ok is False
    assert res.attempts[-1].ok is True


def test_all_fail_returns_not_ok():
    def boom(p):
        raise ValueError("nope")
    r = Router().register("a", boom).register("b", boom)
    res = r.complete("x")
    assert not res.ok
    assert res.text is None
    assert all(not a.ok for a in res.attempts)


def test_priority_ordering():
    r = Router()
    r.register("low", lambda p: "low", priority=50)
    r.register("high", lambda p: "high", priority=1)
    assert r.complete("x").provider == "high"


def test_retries_count():
    hits = {"n": 0}
    def flaky(p):
        hits["n"] += 1
        raise RuntimeError("retry me")
    r = Router(retries=3).register("a", flaky)
    r.complete("x")
    assert hits["n"] == 3

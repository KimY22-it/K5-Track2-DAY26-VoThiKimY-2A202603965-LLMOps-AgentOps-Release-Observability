from lab.canary import StickyRouter


def test_ramp_only_changes_new_sessions():
    router = StickyRouter()
    assert router.bucket("T005") == 8
    router.set_percent(5)
    assert router.assign("T005") == "stable"
    for percent in (25, 50):
        router.set_percent(percent)
        assert router.assign("T005") == "stable"
    router.end_session("T005")
    assert router.assign("T005") == "canary"


def test_bucket_equal_to_threshold_is_stable():
    router = StickyRouter()
    router.set_percent(router.bucket("T006"))
    assert router.assign("T006") == "stable"


def test_abort_drains_only_active_canaries_in_order():
    router = StickyRouter()
    router.set_percent(25)
    assert router.assign("T006") == "canary"
    assert router.assign("T005") == "canary"
    assert router.assign("T033") == "stable"
    assert router.abort() == ["T005", "T006"]
    assert router.aborted and router.canary_percent == 0
    assert router.assign("T005") == "canary"
    router.end_session("T005")
    assert router.abort() == ["T006"]
    router.set_percent(100)
    assert router.assign("T005") == "stable"
    assert router.assign("T006") == "canary"

import pytest

from closures import make_counter, make_endpoint, make_flaky_api, make_logger


def test_counter_keeps_state_between_calls() -> None:
    c = make_counter(10)
    assert (c(), c(), c()) == (11, 12, 13)


def test_counters_are_independent() -> None:
    a, b = make_counter(), make_counter(100, step=5)
    assert (a(), a()) == (1, 2)
    assert b() == 105
    assert a() == 3  # стан a не залежить від b


def test_logger_prefix_and_sink() -> None:
    out: list[str] = []
    log = make_logger("INFO", out.append)
    log("ready")
    assert out == ["[INFO] ready"]


def test_logger_default_sink_is_silent() -> None:
    make_logger("X")("nothing happens")


def test_endpoint_builds_urls() -> None:
    url = make_endpoint("https://api.example.com/v1/")
    assert url("users/7") == "https://api.example.com/v1/users/7"
    assert url("/users", page=2, q="a b") == "https://api.example.com/v1/users?page=2&q=a+b"


def test_endpoint_default_params_can_be_overridden() -> None:
    url = make_endpoint("https://h", default_params={"lang": "uk", "v": "1"})
    assert url("p") == "https://h/p?lang=uk&v=1"
    assert url("p", lang="en") == "https://h/p?lang=en&v=1"


def test_flaky_api_follows_script() -> None:
    api = make_flaky_api([TimeoutError("t"), {"id": 1}])
    with pytest.raises(TimeoutError):
        api("u")
    assert api("u2") == {"id": 1, "url": "u2"}


def test_flaky_api_script_exhausted() -> None:
    api = make_flaky_api([{"ok": True}])
    api("u")
    with pytest.raises(RuntimeError, match="exhausted"):
        api("u")

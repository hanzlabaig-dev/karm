import json

import pytest

from karm import cli, launcher
from karm.cli import _rewrite_argv, main
from karm.config import Item, load


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    monkeypatch.setenv("KARM_CONFIG", str(path))
    monkeypatch.setenv("NO_COLOR", "1")
    return path


@pytest.fixture
def opened(monkeypatch):
    calls = []
    monkeypatch.setattr(launcher, "open_item", lambda item, browser=None: calls.append((item.target, browser)))
    # cli.launch uses the default opener bound at definition time; patch launch defaults.
    original = launcher.launch

    def fake_launch(items, **kw):
        kw["opener"] = lambda item, browser=None: calls.append((item.target, browser))
        return original(items, **kw)

    monkeypatch.setattr(cli, "launch", fake_launch)
    return calls


@pytest.mark.parametrize(
    "argv,expected",
    [
        ([], ["open"]),
        (["work"], ["open", "work"]),
        (["--dry-run"], ["open", "--dry-run"]),
        (["-c", "x.json", "work"], ["-c", "x.json", "open", "work"]),
        (["-q", "list"], ["-q", "list"]),
        (["--version"], ["--version"]),
        (["setup"], ["setup"]),
        (["-n", "--no-color"], ["--no-color", "open", "-n"]),
        (["list", "-q"], ["-q", "list"]),
    ],
)
def test_rewrite_argv(argv, expected):
    assert _rewrite_argv(argv) == expected


def test_add_list_remove(cfg, capsys):
    assert main(["add", "github.com", "-n", "GitHub"]) == 0
    assert main(["add", "code", "--arg", "/tmp"]) == 0
    assert main(["add", "github.com"]) == 1  # duplicate
    data = load(cfg)
    items = data.get().items
    assert [i.type for i in items] == ["url", "app"]
    assert items[1].args == ["/tmp"]

    assert main(["list"]) == 0
    assert "GitHub" in capsys.readouterr().out

    assert main(["move", "2", "1"]) == 0
    assert load(cfg).get().items[0].target == "code"
    assert main(["remove", "GitHub"]) == 0
    assert len(load(cfg).get().items) == 1
    assert main(["rm", "9"]) == 1


def test_open_and_dry_run(cfg, opened):
    main(["add", "https://a.com"])
    main(["add", "https://b.com"])
    main(["disable", "2"])
    assert main(["--dry-run"]) == 0
    assert opened == []
    assert main([]) == 0
    assert opened == [("https://a.com", None)]


def test_open_multiple_profiles_and_browser_override(cfg, opened, monkeypatch):
    monkeypatch.setattr(cli, "resolve_browser", lambda b: ["x"])
    main(["add", "https://a.com", "-p", "work"])
    main(["add", "https://b.com", "-p", "study"])
    assert main(["open", "work", "study", "-b", "firefox"]) == 0
    assert opened == [("https://a.com", "firefox"), ("https://b.com", "firefox")]


def test_profile_shortcut(cfg, opened):
    main(["add", "https://a.com", "-p", "work"])
    main(["add", "https://b.com", "-p", "home"])
    assert main(["home"]) == 0
    assert opened == [("https://b.com", None)]


def test_open_failure_exit_code(cfg, monkeypatch):
    main(["add", "https://a.com"])

    def boom(items, **kw):
        kw["opener"] = lambda item, browser=None: (_ for _ in ()).throw(RuntimeError("nope"))
        return launcher.launch(items, **kw)

    monkeypatch.setattr(cli, "launch", boom)
    assert main([]) == 2


def test_unknown_profile(cfg):
    main(["add", "https://a.com"])
    assert main(["open", "missing"]) == 1


def test_profile_management(cfg, capsys):
    main(["add", "https://a.com", "-p", "work"])
    assert main(["profile", "create", "study", "--from", "work", "--description", "Uni"]) == 0
    assert main(["profile", "create", "study"]) == 1
    assert main(["profile", "rename", "study", "learn"]) == 0
    assert main(["profile", "default", "learn"]) == 0
    assert main(["profile", "set", "learn", "--delay", "1.5"]) == 0
    data = load(cfg)
    assert data.default_profile == "learn"
    assert data.get("learn").delay == 1.5
    assert data.get("learn").description == "Uni"
    assert data.get("learn").items[0].target == "https://a.com"
    assert main(["profile", "delete", "learn", "-y"]) == 0
    assert load(cfg).default_profile == "work"
    capsys.readouterr()
    assert main(["profiles"]) == 0
    assert "work" in capsys.readouterr().out


def test_export_import(cfg, tmp_path, capsys):
    main(["add", "https://a.com", "-p", "work"])
    out = tmp_path / "backup.json"
    assert main(["export", str(out)]) == 0
    assert main(["export", str(out)]) == 1  # exists
    main(["add", "https://b.com", "-p", "work"])
    main(["remove", "1", "-p", "work"])
    assert main(["import", str(out)]) == 0  # merge
    targets = sorted(i.target for i in load(cfg).get("work").items)
    assert targets == ["https://a.com", "https://b.com"]
    assert main(["import", str(out), "--replace"]) == 0
    assert [i.target for i in load(cfg).get("work").items] == ["https://a.com"]
    capsys.readouterr()
    assert main(["export"]) == 0
    assert json.loads(capsys.readouterr().out)["version"] == 2


def test_legacy_config_is_upgraded(cfg):
    cfg.write_text(json.dumps({"websites": ["https://old.com"]}))
    assert main(["add", "https://new.com"]) == 0
    raw = json.loads(cfg.read_text())
    assert raw["version"] == 2
    assert [i["target"] for i in raw["profiles"]["default"]["items"]] == ["https://old.com", "https://new.com"]


def test_first_run_setup(cfg, monkeypatch, opened):
    answers = iter(["github.com", "bad url here", "", "n"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    assert main([]) == 0
    assert load(cfg).get().items[0].target == "https://github.com"
    assert opened == []


def test_doctor_and_path(cfg, tmp_path, capsys):
    assert main(["doctor"]) == 1
    main(["add", str(tmp_path), "-t", "path"])
    assert main(["doctor"]) == 0
    main(["add", str(tmp_path / "gone"), "-t", "path"])
    assert main(["doctor"]) == 1
    capsys.readouterr()
    assert main(["path"]) == 0
    assert capsys.readouterr().out.strip() == str(cfg)


def test_list_json(cfg, capsys):
    main(["add", "https://a.com"])
    capsys.readouterr()
    assert main(["list", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["items"][0]["target"] == "https://a.com"


def test_launch_continues_after_failure():
    seen = []

    def opener(item, browser):
        seen.append(item.target)
        if item.target == "bad":
            raise OSError("fail")

    items = [Item("app", "bad"), Item("app", "good")]
    results = launcher.launch(items, opener=opener)
    assert seen == ["bad", "good"]
    assert [r.ok for r in results] == [False, True]


def test_resolve_browser():
    assert launcher.resolve_browser(None) is None
    assert launcher.resolve_browser("default") is None
    with pytest.raises(LookupError):
        launcher.resolve_browser("definitely-not-a-browser-xyz")

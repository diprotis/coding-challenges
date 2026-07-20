"""Acceptance suite for p05-taskcli. Run: python3 -m pytest p05-taskcli

Drives main() with tmp_path stores + capsys, one section per milestone.
"""
from __future__ import annotations

import argparse
import json

import pytest

from taskcli import build_parser, main


def run(tmp_path, *args):
    """Call main() with a --store pointed at a per-test file. Return exit code."""
    store = tmp_path / "tasks.jsonl"
    return main(["--store", str(store), *args])


# --- Milestone 1: parser + help + no-subcommand ---

def test_build_parser_returns_parser():
    assert isinstance(build_parser(), argparse.ArgumentParser)


def test_top_level_help_is_exit_0():
    with pytest.raises(SystemExit) as exc:
        main(["-h"])
    assert exc.value.code == 0


def test_subcommand_help_is_exit_0():
    with pytest.raises(SystemExit) as exc:
        main(["add", "-h"])
    assert exc.value.code == 0


def test_no_subcommand_is_exit_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        run(tmp_path)
    assert exc.value.code == 2


def test_unknown_subcommand_is_exit_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        run(tmp_path, "frobnicate")
    assert exc.value.code == 2


# --- Milestone 2: add/list round-trip persists to disk ---

def test_add_prints_confirmation(tmp_path, capsys):
    assert run(tmp_path, "add", "ship the release") == 0
    assert capsys.readouterr().out == "added #1: ship the release\n"


def test_add_then_list(tmp_path, capsys):
    run(tmp_path, "add", "ship the release", "--priority", "high")
    run(tmp_path, "add", "reply to Dana")
    capsys.readouterr()  # drain the "added #.." lines
    assert run(tmp_path, "list") == 0
    out = capsys.readouterr().out
    assert out == "[ ] 1 (high) ship the release\n[ ] 2 (med) reply to Dana\n"


def test_persists_as_json_lines_on_disk(tmp_path):
    store = tmp_path / "tasks.jsonl"
    main(["--store", str(store), "add", "buy milk", "--priority", "low"])
    lines = store.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    obj = json.loads(lines[0])
    assert obj["id"] == 1
    assert obj["text"] == "buy milk"
    assert obj["done"] is False
    assert obj["priority"] == "low"


def test_ids_are_monotonic(tmp_path):
    store = tmp_path / "tasks.jsonl"
    for t in ("a", "b", "c"):
        main(["--store", str(store), "add", t])
    ids = [json.loads(l)["id"] for l in store.read_text().splitlines()]
    assert ids == [1, 2, 3]


def test_list_empty_store_is_zero_and_blank(tmp_path, capsys):
    assert run(tmp_path, "list") == 0
    assert capsys.readouterr().out == ""


# --- Milestone 3: done/rm mutate correctly ---

def test_done_hides_from_default_list_but_shows_with_all(tmp_path, capsys):
    run(tmp_path, "add", "one")
    run(tmp_path, "add", "two")
    capsys.readouterr()
    assert run(tmp_path, "done", "1") == 0

    assert run(tmp_path, "list") == 0
    assert capsys.readouterr().out == "[ ] 2 (med) two\n"

    assert run(tmp_path, "list", "--all") == 0
    assert capsys.readouterr().out == "[x] 1 (med) one\n[ ] 2 (med) two\n"


def test_done_persists(tmp_path):
    store = tmp_path / "tasks.jsonl"
    main(["--store", str(store), "add", "one"])
    main(["--store", str(store), "done", "1"])
    obj = json.loads(store.read_text().splitlines()[0])
    assert obj["done"] is True


def test_rm_removes_task(tmp_path, capsys):
    run(tmp_path, "add", "one")
    run(tmp_path, "add", "two")
    capsys.readouterr()
    assert run(tmp_path, "rm", "1") == 0
    assert run(tmp_path, "list", "--all") == 0
    assert capsys.readouterr().out == "[ ] 2 (med) two\n"


def test_rm_persists(tmp_path):
    store = tmp_path / "tasks.jsonl"
    main(["--store", str(store), "add", "one"])
    main(["--store", str(store), "rm", "1"])
    assert store.read_text().strip() == ""


# --- Milestone 4: exit codes ---

def test_done_missing_id_returns_1(tmp_path, capsys):
    run(tmp_path, "add", "one")
    capsys.readouterr()
    assert run(tmp_path, "done", "99") == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_rm_missing_id_returns_1(tmp_path, capsys):
    assert run(tmp_path, "rm", "1") == 1
    assert capsys.readouterr().err != ""


def test_bad_priority_is_exit_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        run(tmp_path, "add", "x", "--priority", "urgent")
    assert exc.value.code == 2


def test_done_non_integer_id_is_exit_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        run(tmp_path, "done", "abc")
    assert exc.value.code == 2


def test_store_defaults_to_env_var(tmp_path, monkeypatch, capsys):
    # No --store: the store path comes from TASKCLI_STORE
    store = tmp_path / "from_env.jsonl"
    monkeypatch.setenv("TASKCLI_STORE", str(store))
    assert main(["add", "via env"]) == 0
    assert store.exists()
    assert json.loads(store.read_text().splitlines()[0])["text"] == "via env"


def test_main_uses_sys_argv_when_none(tmp_path, monkeypatch):
    # main(None) should read sys.argv[1:]; point the store via env to keep it tmp
    store = tmp_path / "argv.jsonl"
    monkeypatch.setenv("TASKCLI_STORE", str(store))
    monkeypatch.setattr("sys.argv", ["taskcli", "add", "from argv"])
    assert main() == 0
    assert store.exists()

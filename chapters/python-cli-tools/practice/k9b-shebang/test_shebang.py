"""Judge for k9b-shebang. Run: python3 -m pytest k9b-shebang

Offline and deterministic: writes files under tmp_path, calls make_executable,
and checks the observable result (first line, x-bit, preserved body). Some cases
(idempotence, custom interpreter) go beyond the plain examples in the README.
"""
from __future__ import annotations

import os

from shebang import make_executable


def _write(tmp_path, name, content):
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return str(p)


def test_first_line_is_the_default_shebang(tmp_path):
    p = _write(tmp_path, "tool.py", "print('hi')\n")
    make_executable(p)
    with open(p, encoding="utf-8") as f:
        first = f.readline()
    assert first == "#!/usr/bin/env python3\n"


def test_file_becomes_executable(tmp_path):
    p = _write(tmp_path, "tool.py", "print('hi')\n")
    make_executable(p)
    assert os.access(p, os.X_OK)


def test_original_content_preserved_below_shebang(tmp_path):
    body = "import sys\nprint('report', sys.argv)\n"
    p = _write(tmp_path, "report.py", body)
    make_executable(p)
    text = open(p, encoding="utf-8").read()
    assert text == "#!/usr/bin/env python3\n" + body


def test_custom_interpreter(tmp_path):
    p = _write(tmp_path, "tool.py", "print('hi')\n")
    make_executable(p, interpreter="/usr/bin/python3")
    first = open(p, encoding="utf-8").readline()
    assert first == "#!/usr/bin/python3\n"


def test_returns_none(tmp_path):
    p = _write(tmp_path, "tool.py", "print('hi')\n")
    assert make_executable(p) is None


# --- corners the README only implies -------------------------------------

def test_idempotent_no_double_shebang(tmp_path):
    # HIDDEN edge: running the build twice must not stack two shebang lines.
    p = _write(tmp_path, "tool.py", "print('hi')\n")
    make_executable(p)
    make_executable(p)
    lines = open(p, encoding="utf-8").read().splitlines()
    assert lines[0] == "#!/usr/bin/env python3"
    assert sum(1 for ln in lines if ln.startswith("#!")) == 1


def test_idempotent_preserves_body(tmp_path):
    # HIDDEN edge: a second call must not corrupt the body either.
    body = "print('once')\n"
    p = _write(tmp_path, "tool.py", body)
    make_executable(p)
    make_executable(p)
    text = open(p, encoding="utf-8").read()
    assert text == "#!/usr/bin/env python3\n" + body


def test_keeps_read_bit_when_adding_execute(tmp_path):
    # HIDDEN edge: adding +x must not wipe the owner-read bit.
    import stat as _stat
    p = _write(tmp_path, "tool.py", "print('hi')\n")
    make_executable(p)
    mode = os.stat(p).st_mode
    assert mode & _stat.S_IRUSR      # still readable by owner
    assert mode & _stat.S_IXUSR      # and now executable by owner

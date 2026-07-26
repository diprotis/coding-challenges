# c2 — `safewrite`  ·  Hard (challenge)  ·  atomic write · os.replace · encodings

Challenge for [Phase 2 — Files: modes, text vs binary, encodings](../../02-files.md).
This is a **challenge**: a scenario and a signature, minimal scaffolding. Figuring out
*how* is the exercise. The judge checks things this brief does not spell out.

## The scenario

You maintain a service that rewrites its own config file on the fly. Last week it got
`SIGKILL`ed by the deploy tooling *mid-write* — right in the middle of `f.write(...)`.
The config file was left half-written: valid up to byte 4,096 and then abruptly
truncated. On restart the service parsed the truncated file, threw a cryptic error, and
refused to boot. An on-call engineer lost an hour to it.

The fix is a discipline every serious config writer, editor, and database uses:
**never write in place.** You write the new contents to a *temporary* file first, and
only once it is completely written do you swap it into place with an **atomic rename**.
A rename on the same filesystem is atomic — at every instant a reader sees *either* the
complete old file *or* the complete new file, **never** a partial one. If the process
dies mid-write, the real config was never touched; only a stray temp file is lost.

Build the primitive that guarantees this: `safewrite`.

## Requirements

- Write `content` to `path`, encoded with `encoding`, such that a concurrent reader of
  `path` never observes a partially-written file.
- Achieve it by writing to a temporary file **in the same directory** as `path`, then
  atomically replacing `path` with it. (Same directory matters: a rename is only atomic
  *within one filesystem*, and `/tmp` is often a different mount than your target.)
- Overwriting an existing `path` must fully replace its contents.
- `content` may contain non-ASCII text; it must round-trip under the given `encoding`.
- Return `None`.

## Signature

```python
def safewrite(path: str, content: str, encoding: str = "utf-8") -> None:
    ...
```

## End-to-end example

```python
>>> safewrite("app.conf", "level = debug\n")
>>> open("app.conf", encoding="utf-8").read()
'level = debug\n'
>>> safewrite("app.conf", "level = info\n")     # atomically replaces it
>>> open("app.conf", encoding="utf-8").read()
'level = info\n'
```

## Hint

<details><summary>One hint (open only if stuck)</summary>

The standard library gives you both halves. `tempfile.mkstemp(dir=...)` creates a
temp file *in a directory you choose* and hands back a file descriptor. `os.replace(src, dst)`
atomically renames `src` onto `dst`, overwriting it. Between them: write, then replace.
Think about what should happen to the temp file if the write itself raises.
</details>

## Run the judge

```bash
python3 -m pytest c2-safewrite
```

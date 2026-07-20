# k1a — `shout`

**Difficulty:** Easy · **Concepts:** the filter pattern, stdout as "the answer" · **Phase:** [01 — Streams & exit codes](../../01-streams.md)

## The scenario

Your on-call alerting pipeline tails a log and greps it for trouble. When a line
matches, you want it to **stand out** in the alert channel — SHOUTED, so a tired
human skimming at 3 a.m. can't miss it. The plan is a classic Unix filter in the
middle of a pipe:

```bash
tail -f app.log | grep -i error | shout | tee -a alerts.txt
```

`shout` is that middle stage: text comes in, the same text comes out **uppercased**,
and nothing else changes. It's the "hello world" of the filter pattern — read work,
write the answer, stay out of the way.

## The tool

This echoes the shape of `tr a-z A-Z` (a character-translating filter). The CLI
wrapper would read `sys.stdin`, call `shout`, and `print` the result to `sys.stdout` —
but the core is a pure function so the judge can test it without a terminal.

## Signature

```python
def shout(text: str) -> str:
    """Return TEXT uppercased."""
```

## Examples

| input | output |
|-------|--------|
| `"error: disk full"` | `"ERROR: DISK FULL"` |
| `"HELLO"` | `"HELLO"` (already upper — unchanged) |
| `""` | `""` (empty in, empty out) |
| `"café"` | `"CAFÉ"` (non-ASCII uppercases too) |
| `"a\nb\n"` | `"A\nB\n"` (newlines and structure preserved) |

## Constraints

- Pure function: no printing, no reading files, no `sys.stdin`. Just `text` in, `str` out.
- Must be correct for non-ASCII text (accented letters, other scripts) and must
  preserve every newline exactly — a filter never adds or drops lines.
- Standard library only.

## Hints

<details><summary>Hint 1 — you are not looping over characters</summary>

Python `str` already knows how to change its own case. There is a single method that
returns a new string with every cased character in upper case. You are looking for a
one-liner.
</details>

<details><summary>Hint 2 — does it handle "café"?</summary>

Yes — Python strings are Unicode, and the case methods follow the Unicode rules, so
`é` → `É` for free. You do **not** need to encode to bytes or touch `codecs`. If you
find yourself reaching for `ord()`/`chr()`, step back.
</details>

## Run the judge

```bash
python3 -m pytest k1a-shout
```

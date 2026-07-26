# Phase 1 — Streams & exit codes

> **In one line:** a real command-line tool talks through three streams — `stdin`, `stdout`, `stderr` — and reports success or failure with an **exit code** the shell obeys. **Assumes:** you can run `python3 script.py` and read a traceback.

Here's a bug you can create in ten seconds. Write a tool that prints its answer *and* a friendly `"processing..."` note, both with plain `print`. Now someone pipes it — `yourtool | sort` — and their sorted output has `processing...` wedged into the data. They redirect it — `yourtool > out.txt` — and `out.txt` is polluted too. Your "friendly note" just corrupted every downstream consumer.

The fix isn't to delete the note; it's to send it through the **right pipe**. Every process is born with three, and knowing which is which is the difference between a script and a *tool*. This phase is that foundation — everything in Parts B–D stands on it.

## 1.1 The three streams

**Intuition.** Picture your program as a box with three hoses. One feeds *in* — `stdin` ("standard input"), the incoming work. Two drain *out*: `stdout` ("standard output", **the answer**) and `stderr` ("standard error", **the commentary** — progress, warnings, errors). What makes Unix tools composable is that the two output hoses go to *different places by default*, and the user re-aims them independently: `stdout` flows down a `|` pipe or into a `>` file, while `stderr` stays stuck to the terminal unless you deliberately redirect it. So the rule writes itself: **the answer goes to `stdout`; everything else goes to `stderr`.** Keep them separate and your tool plays nicely with every other tool ever written.

**Worked example.** Run this one-liner and watch the streams diverge:

```bash
$ python3 -c 'import sys; print("ANSWER"); print("note", file=sys.stderr)'
ANSWER
note
$ python3 -c 'import sys; print("ANSWER"); print("note", file=sys.stderr)' > out.txt
note                 # stderr still hits the terminal...
$ cat out.txt
ANSWER               # ...while ONLY the answer landed in the file
```

The `> out.txt` captured `stdout` — `ANSWER` — but `note` went out the other hose and onto the screen. Not luck; the contract. `2>/dev/null` does the mirror image: silence the commentary, keep the answer.

**Diagram.**

![stdout (green) flows to a pipe or file; stderr (red) stays on the terminal, surviving 2>/dev/null and the | pipe — so redirecting the answer never loses the errors](assets/figures/fig-1-streams-model.png)

**Code anchor.** In Python the three hoses are ready-made file objects on the `sys` module: `sys.stdin`, `sys.stdout`, `sys.stderr`. `print(x)` writes to `sys.stdout` by default; steer anything else to the error hose with the `file=` keyword:

```python
import sys

print("the answer")                      # -> stdout
print("progress: 50%", file=sys.stderr)  # -> stderr
sys.stderr.write("done\n")               # equivalent; write() needs its own \n
```

They're genuine file objects, so `.write()` works too — but unlike `print` it does *not* append a newline, so you supply your own `\n`.

> **Quick check:** For `mytool > data.csv`, where does a line printed with `print("skipping row 3", file=sys.stderr)` show up — in `data.csv`, or on your screen? <details><summary>Answer</summary>On your screen. `> data.csv` redirects **stdout** only; `stderr` is untouched and still points at the terminal. That's exactly why warnings belong on stderr — they stay visible without contaminating `data.csv`.</details>

## 1.2 The filter pattern

**Intuition.** A *filter* is the most well-mannered Unix tool: it reads its work from `stdin`, writes its answer to `stdout`, and sends complaints to `stderr`. Because it doesn't insist on a filename, it can sit in the middle of a pipe — `cat log | yourtool | sort` — and process whatever flows past. "Given no file, read stdin" is the convention that makes a tool a *link in a chain* instead of a dead end. (`grep`, `sort`, `tr`, `sed` are all filters; you'll build several this phase.)

**Worked example.** `sys.stdin` iterates line-by-line, keeping each trailing `\n` — so re-emit with `write` (not a bare `print`) to avoid doubling newlines:

```python
import sys
for line in sys.stdin:          # "log\n", "warn\n", ...
    sys.stdout.write(line.upper())   # keeps the original newline, adds none
```

Pipe `printf 'log\nwarn\n'` through that and you get `LOG\nWARN\n` — lines in equals lines out. Need it all at once? `sys.stdin.read()` slurps the input into one string.

**Shape.** Two ways to consume the input hose, and when each fits:

| You want… | Use | Why |
|---|---|---|
| One line at a time, constant memory | `for line in sys.stdin:` | streams; never holds the whole file |
| The entire input as one string | `sys.stdin.read()` | simplest when input is small |
| Raw **bytes**, not decoded text | `sys.stdin.buffer.read()` | skips text decoding (Phase 2) |

**Code anchor.** The canonical filter skeleton — read stdin, transform, write stdout:

```python
import sys

def main() -> int:
    text = sys.stdin.read()
    sys.stdout.write(text.upper())   # the "transform" is the only tool-specific line
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

That `text.upper()` line is the entire personality of the tool; swap it and you have a different filter — which is literally the `shout` kata below. `sys.stdin.buffer` is the escape hatch for the bytes *before* text decoding; we lean on it in Phase 2.

> **Quick check:** Why iterate `for line in sys.stdin:` instead of `sys.stdin.read().split("\n")` when the input might be a 10 GB log? <details><summary>Answer</summary>Iterating pulls one line at a time and lets each be garbage-collected — **constant memory**. `.read()` loads all 10 GB into RAM at once (and `.split` then doubles it with a list of every line). Streaming is what lets a tiny tool chew through a file far larger than memory — the whole point of Phase 3.</details>

## 1.3 Exit codes

**Intuition.** When a process ends it hands one small integer back to whoever launched it: its **exit code** (exit *status*, return code). The contract is universal — **`0` means success, any non-zero means failure**. This isn't decoration; the shell *reads* that number and branches on it. `A && B` runs `B` only if `A` exited `0`; `A || B` runs `B` only if `A` failed; the variable `$?` holds the last command's code. By convention `1` is a general error and `2` is a *usage* error (bad flags/arguments) — a convention we'll honour deliberately in Part B's CLI contract.

**Worked example.** Three tiny programs and how the shell reacts to each code:

```bash
$ python3 -c 'raise SystemExit(0)'; echo "exit was $?"
exit was 0
$ python3 -c 'raise SystemExit(1)' && echo "you will NOT see this"
$                                    # nothing: && short-circuited on failure
$ python3 -c 'raise SystemExit(1)' || echo "runs because the tool FAILED"
runs because the tool FAILED
```

So `build && deploy` refuses to deploy a broken build; `fetch || alert` fires only when the fetch fails. Your tool's exit code is how it *participates* in that logic.

**Diagram.**

![Truth table: A && B runs B only on exit 0; A || B runs B on exit 1 or 2 — the shell branches on 'is the code zero?', using the codes 0=success, 1=general error, 2=usage error](assets/figures/fig-1-exitcodes.png)

**Code anchor.** Three ways to set the code, all equivalent at the boundary:

```python
import sys

sys.exit(0)             # 0 = success (this is the idiomatic "I'm done, all good")
sys.exit(1)             # 1 = general error
raise SystemExit(2)     # 2 = usage error; SystemExit is what sys.exit raises anyway
```

And the cleanest structure — a `main()` that *returns* the int, with one exit point at the very edge:

```python
def main() -> int:
    if bad_arguments:
        print("usage: mytool FILE", file=sys.stderr)
        return 2          # tell the shell "you called me wrong"
    return 0

if __name__ == "__main__":
    raise SystemExit(main())   # turn the return value into the process's exit code
```

Returning the code (rather than calling `sys.exit` deep in your logic) keeps the logic pure and testable — a test just checks the returned int. That split is why the `errcat` challenge's function *returns* its code: the thin `__main__` wrapper is the only thing that talks to the OS. **`return`/`sys.exit(n)`/`raise SystemExit(n)` are three faces of one coin** — `return` from `main` works only because the wrapper feeds it to `SystemExit`, and a bare `main()` returning `None` is treated as `0`.

> **Quick check:** A colleague's script ends with `sys.exit("no config file found")` — a *string*, not an int. Success or failure, and what prints? <details><summary>Answer</summary>Failure. `sys.exit(s)` with a non-int, non-None argument prints `s` to **stderr** and sets the exit code to **1**. So the message shows up as a diagnostic and `$?` is `1` — which is usually what you want, though passing the int explicitly is clearer.</details>

## 1.4 Buffering & flushing (the gotcha)

**Intuition.** Writes to `stdout` don't always hit the destination instantly — the runtime *buffers* them for speed, and the mode depends on where stdout points. To a **terminal** it's *line-buffered* (flushed on every `\n`, so output appears live); to a **pipe or file** it's *block-buffered* (held until a ~8 KB block fills). That's why a long-running tool can look frozen when piped — the output is real, just stuck in the buffer. `flush=True` (or `sys.stdout.flush()`) forces it out now.

**Worked example & code.** Force a flush when timing matters; guard the classic pipe hazard:

```python
import sys

print("working...", end="", flush=True)   # appears immediately, even into a pipe

# When a downstream reader (| head) closes the pipe early, the next write raises:
try:
    for i in range(10_000_000):
        print(i)
except BrokenPipeError:
    sys.exit(0)          # `yourtool | head -3` closed the pipe — a normal, clean stop
```

Pipe a million-line loop into `head -3` and the reader quits after three lines; your next `print` hits a closed pipe and Python raises **`BrokenPipeError`**. Catching it stops the loop cleanly instead of letting an uncaught traceback erupt from deep in your code — that's why filters don't spew a stack trace when you `head` a huge stream. (Python may still print a one-line `Exception ignored...` note as it flushes stdout at shutdown; silencing even that means redirecting stdout to `os.devnull` before exit — more than most filters bother with.)

> **Quick check:** You run `mytool | grep foo` and see *nothing* for 30 seconds, though `mytool` alone prints instantly. Bug, or buffering? <details><summary>Answer</summary>Almost certainly buffering. Into the pipe, stdout switched from line-buffered to block-buffered, so output is accumulating until a block fills (or the program ends). Add `flush=True` to the prints (or run Python with `-u`) to see it live. The data isn't lost — it's queued.</details>

## Exercises

**E1.1 — Predict the streams (reader-solved).** Given this program saved as `tool.py`:

```python
import sys
print("result=42")
print("warning: using defaults", file=sys.stderr)
raise SystemExit(3)
```

For each command, state (a) what appears **on the terminal**, (b) what lands **in `out.txt`** if a file is written, and (c) the value of `echo $?`:

1. `python3 tool.py`
2. `python3 tool.py > out.txt`
3. `python3 tool.py 2>/dev/null`
4. `python3 tool.py && echo NEXT`

<details><summary>Answer</summary>

1. **Terminal:** both lines — `result=42` (stdout) and `warning: using defaults` (stderr) — appear on screen. Their relative order isn't guaranteed (separate buffers), so don't rely on it. **`$?` = 3.**
2. **Terminal:** only `warning: using defaults` (stderr isn't redirected). **`out.txt`:** `result=42\n` (stdout only). **`$?` = 3.**
3. **Terminal:** only `result=42`; `2>/dev/null` discards stderr. **`$?` = 3.**
4. **Terminal:** both lines print, but `NEXT` does **not** — the tool exited `3` (non-zero = failure), so `&&` short-circuits and skips `echo`. **`$?` = 3** (the code of the last command that actually ran, `tool.py`).

The through-line: `stdout` and `stderr` are redirected *independently*, and the exit code drives `&&`/`||` regardless of what was printed.
</details>

**E1.2 — See it live (hands-on).** In a real terminal, run:

```bash
python3 -c 'import sys; print(1); print(2, file=sys.stderr)' 2>/dev/null
```

Explain what you see and why. Then predict, *before running*, what `... 1>/dev/null` (redirect **stdout** instead) prints — and run it to confirm. <details><summary>Answer</summary>The first command prints only `1`: `2>/dev/null` throws away **stderr** (fd 2), so the `2` vanishes while the stdout `1` survives. Swapping to `1>/dev/null` redirects **stdout** (fd 1) to the void, so you see only `2` — the stderr line. The digits map to the file descriptors: `1` is printed to fd 1 (stdout), `2` to fd 2 (stderr), which is a handy mnemonic. This is the whole phase in one line: two output streams, redirected independently.</details>

**Self-check:**
- [ ] I can say which stream survives `> out.txt` and which survives `2>/dev/null`, and why errors belong on stderr.
- [ ] I can write the filter skeleton (read `sys.stdin`, write `sys.stdout`) from memory.
- [ ] I can set an exit code three ways and explain how `&&`/`||` branch on it.
- [ ] I can explain why a piped tool looks "frozen" (buffering) and what `BrokenPipeError` means.

**Practice:** now do the katas [`practice/k1a-shout`](practice/k1a-shout/) (E — the filter's transform) and [`practice/k1b-teeish`](practice/k1b-teeish/) (M — one input, two outputs), then the challenge [`practice/c1-errcat`](practice/c1-errcat/) (H — stdout for data, stderr for errors, and a real exit code). See the PRACTICE MAP in [`roadmap.md`](roadmap.md).

> **Gate 1** — all `practice/k1*` and `practice/c1*` judges green + the self-check boxes ticked before Phase 2.

**Next:** [`02-files.md`](02-files.md) — the same streams, but pointed at files on disk: `open()` modes, text vs. binary, and the encoding choices that decide whether your tool crashes on `café`.

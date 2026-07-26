# Phase 2 — Files: modes, text vs binary, encodings

> **In one line:** `open()` gives you a `str` view or a `bytes` view of a file, and the boundary between them — the *encoding* — is where CLI tools quietly break. **Assumes:** phase 1 (a stream carries bytes; `stdin`/`stdout` are text layers wrapped over a raw byte stream).

You wrote a little note tool. It works flawlessly on your Mac. A teammate on Windows runs it, pastes in a paragraph with a "smart quote" and an em-dash — and it crashes with `UnicodeDecodeError`. Or worse: it doesn't crash, it silently writes `Ã©` where a `é` should be. You didn't change a line of code. The only difference is which *encoding* `open()` picked by default on their machine. This phase makes that choice explicit so your tool behaves the same everywhere — and teaches you to predict the crash before it happens.

## 2.1 `open()` modes — read, write, append, or refuse to clobber

**Intuition.** `open(path, mode)` returns a file object, and the `mode` string is a tiny instruction set: *what do I intend to do, and what should happen if the file is (or isn't) already there?* Get it wrong and you either can't write, or — the classic disaster — you open a file with `"w"` "just to read it" and instantly wipe it to empty.

**Worked example.** Four single-letter modes cover almost everything. Here is exactly what each does, verified on CPython 3.12:

| Mode | Read? | Write? | Creates if missing? | Truncates existing? | Cursor starts at | If file already exists |
|------|:-----:|:------:|:-------------------:|:-------------------:|:----------------:|------------------------|
| `r`  |  yes  |   no   |  no → `FileNotFoundError` |     no     |      start       | opens for reading |
| `w`  |  no   |  yes   |         yes         |    **yes**    |      start       | **contents wiped to empty** |
| `a`  |  no   |  yes   |         yes         |      no       |     **end**      | writes land after existing bytes |
| `x`  |  no   |  yes   |         yes         |     n/a       |      start       | **`FileExistsError`** |

Two modifiers combine with any of those:

- **`+`** adds the missing direction: `r+` = read *and* write (file must exist, not truncated); `w+` = read *and* write but still truncates on open; `a+` = read *and* append.
- **`b`** switches to *binary* — `rb`, `wb`, `ab`, `xb`. That's the subject of 2.2.

`x` is the quiet hero. It is **exclusive create**: "make this file, but only if it doesn't already exist." It is the safe "don't clobber" mode — where `w` would silently destroy an existing file, `x` raises `FileExistsError` and lets you back out. Reach for it whenever creating a *new* file is the whole point (a fresh export, a lock file, an atomic staging file).

> **Quick check:** You run `open("notes.txt", "w")` on a file that already has 500 lines in it, planning to read them. What state is `notes.txt` in now? <details><summary>Answer</summary>Empty. `"w"` truncates on open — the moment `open()` returned, all 500 lines were gone, before you read a byte. To read, use `"r"`; to add without destroying, use `"a"`; to read *and* write existing content, use `"r+"`.</details>

## 2.2 Text mode vs binary mode — the big one

**Intuition.** This is the concept the whole phase pivots on. A file on disk is *always* just bytes — numbers from 0 to 255. **Text mode** (the default, `"r"`) hands you a `str`: on the way in it *decodes* those bytes into characters using an encoding, and translates line endings; on the way out it *encodes* your `str` back to bytes. **Binary mode** (`"rb"`) hands you the raw `bytes` with **no** decoding and **no** translation. `open(p)` gives you `str`; `open(p, "rb")` gives you `bytes`. That's the entire distinction — and it's why "how many bytes" and "how many characters" are different questions the moment your text leaves ASCII.

**Worked example.** Put the four characters `café` in a file (UTF-8) and read it both ways:

```python
open("f.txt", "w", encoding="utf-8").write("café")

open("f.txt", encoding="utf-8").read()   # text  -> 'café'   (str, len 4)
open("f.txt", "rb").read()               # binary -> b'caf\xc3\xa9' (bytes, len 5)
```

Four characters, but **five** bytes: `é` is stored as the two bytes `c3 a9` in UTF-8. The hex is `63 61 66 c3 a9`. Text mode decoded those five bytes back into the 4-character string; binary mode left them exactly as they sat on disk. (This is the intuition behind why a byte count and a character count disagree on non-ASCII input — worth *understanding*, but building that counter is your challenge-01 work, not this phase's.)

**Diagram.**

![Text mode decodes the 5 disk bytes into the 4-character str "café"; binary mode hands back all 5 bytes untouched — byte width is not char count for non-ASCII.](assets/figures/fig-2-text-vs-binary.png)

**Code anchor — which do you want?** Reach for **binary** whenever the bytes *are* the data and must not be reinterpreted: images, `.zip`/`.png`/`.gz`, hashing, magic-number sniffing, or copying a file verbatim. Reach for **text** when you genuinely want characters — and then always name the encoding (next):

```python
with open("photo.png", "rb") as f:      # bytes: never decode a PNG
    header = f.read(8)                   # b'\x89PNG\r\n\x1a\n'

with open("notes.txt", encoding="utf-8") as f:  # str: real text
    body = f.read()
```

> **Quick check:** `open("photo.png").read()` (text mode, default). Why is this a bug waiting to happen? <details><summary>Answer</summary>Text mode tries to *decode* the PNG's bytes as text. A PNG is not valid UTF-8, so you'll hit `UnicodeDecodeError` on the first non-decodable byte — and even if it didn't raise, universal-newline translation would corrupt any `\r\n` byte pairs. Binary data must be read in binary mode.</details>

## 2.3 Encodings — and why you must always name one

**Intuition.** An *encoding* is the codebook that maps characters to bytes and back. UTF-8 is the one right default for the modern world: it encodes all of Unicode, and ASCII is a subset (so plain English is byte-identical). The trap: if you *don't* pass `encoding=`, Python uses the **platform default** — UTF-8 on Mac/Linux, but historically **cp1252** on Windows. That's the invisible difference that makes "works on my machine" a lie. **Always pass `encoding="utf-8"` explicitly.** (Python 3.15 will finally default to UTF-8; until you can assume that everywhere, be explicit.)

**Worked example — the byte width of one string.** Take `"héllo wörld"` (11 characters, two of them non-ASCII) and encode it four ways. Exact byte counts, computed on 3.12:

![Same 11-character string: ASCII cannot encode it at all, latin-1 fits it in 11 bytes, UTF-8 spends 13 (the two accented chars cost 2 bytes each), UTF-16 spends 24 (2 bytes per char plus a 2-byte BOM).](assets/figures/fig-2-encoding-widths.png)

- **ascii** — `UnicodeEncodeError`. `é` and `ö` aren't in ASCII's 128 characters; it can't represent them at all.
- **latin-1** — 11 bytes. One byte per character *here*, but latin-1 only covers Western European letters; hand it `日本語` and it fails too.
- **utf-8** — 13 bytes. Nine ASCII characters cost 1 byte each; `é` and `ö` cost 2 each. Variable width is the price of covering all of Unicode compactly.
- **utf-16** — 24 bytes. 2 bytes per character (22) **plus a 2-byte byte-order mark** at the front. Fixed-ish width, bigger for mostly-ASCII text, and it carries that BOM.

**When decoding goes wrong.** `UnicodeDecodeError` fires when you read bytes as an encoding they aren't. Read a UTF-16 file as UTF-8 and the leading BOM byte `0xff` isn't a valid UTF-8 start byte — instant crash. The `errors=` argument controls the response when decoding:

```python
raw = b"caf\xe9"                       # 'café' in latin-1; 0xe9 is invalid UTF-8
raw.decode("utf-8")                    # errors="strict" (default) -> UnicodeDecodeError
raw.decode("utf-8", errors="replace")  # 'caf�'  -> 'caf' + the � replacement char
raw.decode("utf-8", errors="ignore")   # 'caf'        -> the bad byte silently dropped
```

`"strict"` is the right default — fail loud on bad data. `"replace"` is acceptable for a *display* tool where showing `caf�` beats crashing. `"ignore"` deletes data silently and is almost never what you want. `str.encode` / `bytes.decode` are the method-level versions of the same conversion (they're what text-mode `open` calls for you).

**The BOM gotcha.** A *byte-order mark* is a few marker bytes some tools prepend. UTF-8 files exported from Excel/Notepad often start with the 3-byte BOM `ef bb bf`. Read such a file as plain `"utf-8"` and the BOM survives as a stray leading `﻿` character (your first key looks like `"﻿name"` and lookups mysteriously miss). Read it as `"utf-8-sig"` and Python strips the BOM for you. UTF-16 *requires* its BOM to know byte order — which is why re-encoding UTF-16 → UTF-8 (your `reencode` kata) has to route through `str` and let the codecs handle the marks.

> **Quick check:** A config file arrives from a Windows user; your loader does `open(path).read()` (no `encoding=`) and it works on their box but throws `UnicodeDecodeError` on your Linux CI. What's the one-word fix? <details><summary>Answer</summary>`encoding="utf-8"` (explicitly, on both ends). Their machine defaulted to cp1252, which happily decoded the bytes; your CI defaulted to UTF-8, which rejected a non-UTF-8 byte. Naming the encoding removes the platform dependency — and if the file truly *is* cp1252, name *that* so both machines agree.</details>

## 2.4 `with` blocks and reading strategy

**Intuition.** `open()` acquires an operating-system resource (a file handle); you must release it. `with open(...) as f:` is a *context manager* — it guarantees `f.close()` runs when the block exits, **including if an exception is thrown mid-block**. A bare `f = open(...)` followed by `f.close()` leaks the handle whenever anything between them raises. Always use `with`.

```python
with open("notes.txt", encoding="utf-8") as f:
    body = f.read()        # whole file into one str
# f is closed here — even if .read() had raised
```

**Whole file vs line by line.** `.read()` pulls the entire file into memory as one object — fine for a config file, a disaster for a 10 GB log. Iterating the file object yields one line at a time in constant memory:

```python
with open("huge.log", encoding="utf-8") as f:
    for line in f:         # one line at a time; memory stays flat
        ...
```

That constant-memory habit is the whole of Phase 3 — hold the thought.

**Newlines.** In text mode, Python does *universal newline* translation: on read, `\r\n` (Windows) and `\r` (old Mac) both become `\n`, so `for line in f` behaves the same everywhere; on write, `\n` becomes the platform ending. The `newline=` argument overrides this — `newline=""` disables translation so bytes pass through verbatim (essential when writing files whose exact bytes matter, like the `safewrite` challenge, and required by the `csv` module later). Binary mode never translates newlines at all — `b"a\r\nb"` stays `b"a\r\nb"`.

> **Quick check:** Why does the `csv` module's docs insist you open files with `newline=""`? <details><summary>Answer</summary>CSV fields can contain embedded newlines inside quoted values. If text mode translated newlines, it could mangle those in-field line breaks. `newline=""` hands the raw line endings to the csv parser, which does its own correct newline handling.</details>

## Exercises

**E2.1 — Predict the mode (reader-solved).** What does `open("report.txt", "x")` do (a) when `report.txt` does *not* exist, and (b) when it *does*? Why is this safer than `"w"` for creating a brand-new file? <details><summary>Answer</summary>(a) It creates `report.txt`, opens it for writing, cursor at the start, and returns the file object — same as `"w"` on a missing file. (b) It raises `FileExistsError` and does **not** touch the existing file. That's the safety: `"w"` would *silently truncate* an existing `report.txt` to empty, destroying data; `"x"` refuses and forces you to handle the collision (pick a new name, prompt, or abort). Exclusive-create is the right mode any time overwriting an existing file would be a bug — fresh exports, lock files, the staging file in an atomic write.</details>

**E2.2 — Trigger the crash yourself (hands-on).** In a real terminal, make Python write a UTF-16 file and then read it *wrong*:

```bash
python3 -c 'open("u16.txt","w",encoding="utf-16").write("héllo")'
python3 -c 'print(open("u16.txt",encoding="utf-8").read())'   # watch this fail
```

The second command should raise `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0` — that `0xff` is the UTF-16 BOM, which UTF-8 rejects as an invalid start byte. Now fix it two ways and confirm both print `héllo`: read it with the correct `encoding="utf-16"`, then peek at the raw bytes with `python3 -c 'print(open("u16.txt","rb").read())'` to *see* the `\xff\xfe` BOM and the `\x00`-interleaved ASCII that made UTF-8 choke. You've now reproduced, diagnosed, and fixed the single most common encoding bug in CLI tools.

**Practice:** now do the katas [`practice/k2a-reencode`](practice/k2a-reencode/) (convert bytes between encodings, UTF-16 → UTF-8) and [`practice/k2b-hexpeek`](practice/k2b-hexpeek/) (dump a file's leading bytes as hex — binary mode or bust), then the challenge [`practice/c2-safewrite`](practice/c2-safewrite/) (write a config file *atomically* so a crash mid-write can never leave it half-written). See the PRACTICE MAP in the [roadmap](roadmap.md).

> **Gate 2** — all `practice/k2*` and `practice/c2*` judges green + self-checks ticked before Phase 3. You should be able to state, without notes, why `open(p)` and `open(p, "rb")` return different *types*, and name the encoding trap that makes a tool "work on my machine."

**Next:** [`03-pathlib-and-scale.md`](03-pathlib-and-scale.md) — that "iterate, don't `.read()`" habit becomes the tool for processing files larger than RAM, and `pathlib` replaces every fragile bit of string path-munging.

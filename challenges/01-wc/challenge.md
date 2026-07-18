# Build Your Own wc Tool

Source: https://codingchallenges.fyi/challenges/challenge-wc (fetched 2026-07-18)

Build `ccwc` (Coding Challenges wc) — your own version of the Unix `wc` command-line
tool: count bytes, lines, words, and characters in a file or stdin.

## Test fixture

Download `test.txt`:
https://www.dropbox.com/scl/fi/d4zs6aoq6hr3oew2b6a9v/test.txt?rlkey=20c9d257pxd5emjjzd1gcbn03&dl=1

Stored in this repo at `tests/fixtures/test.txt`.

## Steps and expected outputs

All expected outputs below are against the downloaded `test.txt`.

**Step One — `-c` (byte count)**
```
$ ccwc -c test.txt
  342190 test.txt
```

**Step Two — `-l` (line count)**
```
$ ccwc -l test.txt
    7145 test.txt
```

**Step Three — `-w` (word count)**
```
$ ccwc -w test.txt
   58164 test.txt
```

**Step Four — `-m` (character count, locale-aware)**
```
$ ccwc -m test.txt
  339292 test.txt
```
(Equals the byte count when the locale doesn't support multibyte characters.)

**Step Five — default (no flags = `-l -w -c`)**
```
$ ccwc test.txt
    7145   58164  342190 test.txt
```

**Final Step — read stdin when no filename given**
```
$ cat test.txt | ccwc -l
    7145
```

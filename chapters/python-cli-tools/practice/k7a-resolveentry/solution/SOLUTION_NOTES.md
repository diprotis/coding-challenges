# Notes — `resolveentry`

## The idiom

```python
if ":" not in spec:
    raise ValueError(f"entry-point spec has no ':': {spec!r}")
module_path, _, attr_path = spec.partition(":")
obj = importlib.import_module(module_path)
for name in attr_path.split("."):
    obj = getattr(obj, name)
return obj
```

Three moves: **split**, **import**, **walk**.

- **`partition(":")`** splits on the *first* colon only and always returns a 3-tuple
  `(left, sep, right)`. That's safer than `spec.split(":")`, which would over-split a
  spec that (hypothetically) had two colons. The `_` throwaway is the `":"` separator.
- **`importlib.import_module(module_path)`** is the programmatic form of `import`. Given
  `"os.path"` it returns the module object — the *same* object you'd get from
  `import os.path; os.path`. It handles the dotted path (packages within packages) for you.
- **The `getattr` loop** walks the attribute path. For `"main"` it runs once; for
  `"OrderedDict.fromkeys"` it runs twice — `getattr(collections, "OrderedDict")` then
  `getattr(OrderedDict, "fromkeys")`. Reassigning `obj` each iteration is the whole trick.

## Why let `ImportError` propagate?

Notice there's no `try/except` around the import. If the module doesn't exist,
`import_module` raises `ModuleNotFoundError` (a subclass of `ImportError`) and we let it
fly. A launcher that swallowed that error would leave the user staring at a silent no-op;
propagating it means they see *exactly* which module couldn't be found. The only error we
raise ourselves is the `ValueError` for a malformed spec, because "no colon" isn't an
import failure — it's a grammar failure, caught before we even try to import.

## Why call it to confirm, not just compare identity?

The judge checks `resolve_entry("os.path:join") is os.path.join` — real identity, because
a plain function object is the same object however you reach it. But for
`OrderedDict.fromkeys` the judge *calls* it instead: accessing a classmethod produces a
fresh bound-method object each time, so `is` would fail even though the resolution is
correct. Calling and checking the result sidesteps that.

## How it maps to a real tool

This is `importlib.metadata.EntryPoint.load()` in miniature. When you write
`ccwc = "ccwc.cli:main"` in `[project.scripts]` and install the package, the generated
shim in `.venv/bin/ccwc` does `from ccwc.cli import main; sys.exit(main())` — which is
just this resolution hard-coded for one spec. Plugin systems (pytest, flake8, console
scripts generally) call the *dynamic* version — this function — to turn a config string
into runnable code at load time. You just built the engine under the packaging magic.

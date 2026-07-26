import sys

print("result=42")
print("warning: using defaults", file=sys.stderr)
raise SystemExit(3)
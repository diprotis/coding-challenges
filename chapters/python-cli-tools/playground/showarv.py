import sys


def main() -> int:
    args = sys.argv[1:]
    print(f"got {len(args)} args: {args}")
    return 0


if __name__ == "__main__":
    main()
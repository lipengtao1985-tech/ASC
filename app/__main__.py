"""Allow: python -m app ... when the parent of app is on sys.path."""
from cli import main

if __name__ == "__main__":
    raise SystemExit(main())

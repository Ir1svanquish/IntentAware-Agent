"""PyInstaller entry point for the Windows desktop executable."""

import sys

from intentaware.__main__ import main


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or ["--vision-preview"]))

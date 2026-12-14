"""Shared Windows launcher for start.bat and the portable executable."""

import sys

from intentaware.__main__ import main


if __name__ == "__main__":
    args = sys.argv[1:]
    if not {"--demo", "--manual", "--vision-preview"}.intersection(args):
        args = ["--vision-preview", *args]
    raise SystemExit(main(args))

"""Allow ``python -m root_bricks``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())

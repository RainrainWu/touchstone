"""Run the command from a checkout or an installed package."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from touchstone.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())

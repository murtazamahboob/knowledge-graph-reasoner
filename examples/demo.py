"""Demo: build the knowledge graph from the bundled fictional corpus,
run inference, flag the seeded contradiction, and answer a multi-hop
question. Run: python examples/demo.py  (or: kgraph demo)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from kgraph.cli import cmd_demo  # noqa: E402


class _Args:
    pass


def main() -> None:
    raise SystemExit(cmd_demo(_Args()))


if __name__ == "__main__":
    main()

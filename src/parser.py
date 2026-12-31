import argparse
from pathlib import Path

from .options import DiffMode, Game, WorkMode

parser = argparse.ArgumentParser(description="🟉 🟊 ⚝ ⛦ Hoshimi Toolkit ⛦ ⚝ 🟊 🟉")

work_mode = parser.add_mutually_exclusive_group(required=True)
work_mode.add_argument("--remote", action="store_true", help="Download from server")
work_mode.add_argument("--local", action="store_true", help="Extract local assets")

diff_mode = parser.add_mutually_exclusive_group(required=True)
diff_mode.add_argument("--diff", action="store_true", help="Only process new assets")
diff_mode.add_argument("--all", action="store_true", help="Always download everything")

game = parser.add_mutually_exclusive_group(required=True)
game.add_argument("--ipr", action="store_true", help="Idoly Pride")
game.add_argument("--gakumas", action="store_true", help="Gakuen Idolmaster")

parser.add_argument("--assets", type=Path, default=None, help="Folder to the game assets (force local mode)")


def parse() -> tuple[WorkMode, DiffMode, Game, Path | None]:
    args = parser.parse_args()

    work = WorkMode.local if (args.assets is not None or args.local) else WorkMode.remote
    diff = DiffMode.all if args.all else DiffMode.diff
    game = Game.gakumas if args.gakumas else Game.ipr

    return (work, diff, game, args.assets)

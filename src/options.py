import os
import re
from enum import Enum

UNITY_VERSION = "2022.3.22f1"

CPU_THREADS = max(1, int(os.cpu_count() or 1) // 2)
"""adjust this according to your hardware"""
MAX_RETRY = 5
"""number of attempts to download an asset"""
OPTIMIZE = False
"""use better algorithm to save the images (slower)"""
LOSSLESS = False
"""save the images losslessly (larger)"""
FORMAT = "png"  # "jpg" | "png" | "webp"
"""image format"""

FILTER = re.compile(r"(.*(img|sud).*)")
"""
the regular expression for assets to download
see: https://regexr.com/
"""


class DiffMode(Enum):
    diff = 0
    all = 1


class Game(Enum):
    ipr = 0
    gakumas = 1


class WorkMode(Enum):
    remote = 0
    local = 1


class MagicStrings:
    @staticmethod
    def get(game: Game) -> tuple[bytes, bytes]:
        match game:
            case Game.ipr:
                return (
                    bytes.fromhex("db3cf044ca27e0fbe672bc4c507bda5b"),
                    bytes.fromhex("1c6e6f9255c0e5412712f4010225e378"),
                )
            case Game.gakumas:
                return (
                    bytes.fromhex("9d8dfd7b1371612846f7ba44e01af160"),
                    bytes.fromhex("1c6e6f9255c0e5412712f4010225e378"),
                )

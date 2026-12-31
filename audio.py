import os
import re
import threading
import warnings
from concurrent.futures import ALL_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

import UnityPy

from src import ENV
from src.logging import logger
from src.options import CPU_THREADS, UNITY_VERSION, Game

warnings.simplefilter("ignore", UnityPy.exceptions.UnityVersionFallbackWarning)
UnityPy.config.FALLBACK_UNITY_VERSION = UNITY_VERSION

lock = threading.Lock()


PATTERN: dict[re.Pattern, bool] = {
    re.compile(r"music_short"): True,
    re.compile(r".*"): False,
}

countCurrent = 0
countTotal = 0


def __extract(file: Path, folder: Path):
    global countCurrent

    for key, val in PATTERN.items():
        if re.search(key, file.name):
            resolution = val
            break

    if not resolution:
        with lock:
            countCurrent += 1
        return

    try:
        asset = UnityPy.load(file.read_bytes())

        for obj in asset.objects:
            if obj.type.name == "AudioClip":
                clip = obj.read()

                for name, data in getattr(clip, "samples", {}).items():
                    dest = folder.joinpath(name)

                    with lock:
                        countCurrent += 1

                    if dest.is_file():
                        logger.info(f'({countCurrent}/{countTotal}) "{name}" skipped')
                    else:
                        with open(str(dest), "wb") as f:
                            f.write(data)
                        logger.info(f'$S({countCurrent}/{countTotal}) "{name}" extracted')
    except Exception as e:
        with lock:
            countCurrent += 1
        logger.error(f'"{file.name}" failed to extract\n\t{e}')


def main(game: Game):
    assetPath = Path(os.path.join(ENV, game.name, "UnobfuscateAssets"))
    contents = list(assetPath.glob("**/sud/*"))

    exportFolder = Path(os.path.join(ENV, "extracted_audio", game.name))
    exportFolder.mkdir(parents=True, exist_ok=True)

    global countTotal
    countTotal = len(contents)

    executor = ThreadPoolExecutor(max_workers=CPU_THREADS)
    allTasks = [executor.submit(__extract, file, exportFolder) for file in contents]
    wait(allTasks, return_when=ALL_COMPLETED)

    logger.info("Extraction finished")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="🟉 🟊 ⚝ ⛦ Audio Toolkit ⛦ ⚝ 🟊 🟉")

    game = parser.add_mutually_exclusive_group(required=True)
    game.add_argument("--ipr", action="store_true", help="Idoly Pride")
    game.add_argument("--gakumas", action="store_true", help="Gakuen Idolmaster")

    args = parser.parse_args()

    if args.gakumas:
        logger.error("Audio Files for Gakumas are already .mp3 files~")
    else:
        main(Game.ipr)

import os
import threading
import time
from concurrent.futures import ALL_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

import requests

from . import ENV
from .logging import logger
from .options import CPU_THREADS, FILTER, MAX_RETRY, Game

lock = threading.Lock()

countCurrent = 0
countError = 0
countTotal = 0

existingFilenames: set[str] = {}

session = requests.Session()
"""shared connection pool reused by all download threads"""


def __download(url: str, filePath: Path):
    for i in range(MAX_RETRY):
        try:
            r = session.get(url, timeout=30)
            if r.status_code == 200:
                filePath.write_bytes(r.content)
                return
            else:
                raise ConnectionError(f"Status: {r.status_code}")
        except Exception as e:
            logger.debug(f'Failed to download "{url}" - {e}')
            if i < MAX_RETRY - 1:
                time.sleep(5 * (i + 1))

    raise TimeoutError


def __downloadSingle(path: Path, item: dict, _type: str, url_format: str, game: Game):
    """
    ## url_format:
        - IPR:      https://d2ilil7yh5oi1v.cloudfront.net/solis-{v}-{type}/{o}?generation={g}&alt=media
        - Gakumas:  https://object.asset.game-gakuen-idolmaster.jp/{o}
    """
    global countCurrent
    global countError

    md5 = item["md5"]
    if md5 in existingFilenames:
        with lock:
            countCurrent = countCurrent + 1
        logger.warning(f'({countCurrent}/{countTotal}) File "{md5}" already exists')
        return

    if not FILTER.search(item["name"]):
        with lock:
            countCurrent = countCurrent + 1
        logger.info(f'$S({countCurrent}/{countTotal}) File "{md5}" skipped')
        return

    try:
        if game is Game.gakumas:
            url = url_format.format(
                o=str(item["objectName"]),
                type=str(item["type"]),
            )
        else:
            url = url_format.format(
                v=str(item["uploadVersionId"]),
                o=str(item["objectName"]),
                g=str(item["generation"]),
                type=str(_type),
            )

        __download(url, path.joinpath(md5))
        with lock:
            countCurrent += 1
        logger.info(f'$S({countCurrent}/{countTotal}) File "{md5}" downloaded')
    except Exception as e:
        with lock:
            countCurrent += 1
            countError += 1
        logger.error(f'({countCurrent}/{countTotal}) File "{md5}" failed to download\n\t{e}')


def DownloadAll(jsonDB: dict, game: Game):
    downloadPath = os.path.join(ENV, game.name, "Assets")
    path = Path(downloadPath)
    path.mkdir(parents=True, exist_ok=True)
    contents = path.glob("**/*")

    global existingFilenames
    existingFilenames = {file.name for file in contents if file.is_file()}

    assetBundleList: list = jsonDB["assetBundleList"]
    resourceList: list = jsonDB["resourceList"]

    global countCurrent, countError, countTotal
    countCurrent = 0
    countError = 0

    # one md5 is one file on disk; duplicates in the manifest are only queued once
    seen: set[str] = set()
    workItems: list[tuple[dict, str]] = []
    for kind, items in (("assetbundle", assetBundleList), ("resources", resourceList)):
        for item in items:
            if item["md5"] not in seen:
                seen.add(item["md5"])
                workItems.append((item, kind))

    countTotal = len(workItems)
    logger.info(f"Started processing {countTotal} assets...")

    executor = ThreadPoolExecutor(max_workers=CPU_THREADS)
    urlFormat: str = jsonDB["urlFormat"]

    allTasks = [executor.submit(__downloadSingle, path, item, kind, urlFormat, game) for item, kind in workItems]

    wait(allTasks, return_when=ALL_COMPLETED)

    logger.info(f"Download finished with {countError} error(s)")

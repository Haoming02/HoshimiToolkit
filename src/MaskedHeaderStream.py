import os
import re
import threading
from concurrent.futures import ALL_COMPLETED, ThreadPoolExecutor, wait
from functools import lru_cache
from pathlib import Path

from . import ENV
from .logging import logger
from .options import CPU_THREADS, Game

lock = threading.Lock()

UNITY_SIGNATURE = b"\x55\x6e\x69\x74\x79"
MD5_PATTERN = re.compile(r"^[0-9a-f]{32}$")

countCurrent = 0
countError = 0
countTotal = 0


def __unobfuscate(
    path: Path,
    outputPath: Path,
    dict_md5_name: dict,
    dict_md5_type: dict,
    jsonDB: dict,
    offset: int = 0,
    streamPos: int = 0,
    headerLength: int = 256,
):
    global countCurrent
    global countError

    buff = path.read_bytes()
    md5 = path.name
    name = dict_md5_name[md5]
    rev = str(jsonDB["revision"])

    if buff[0:5] == UNITY_SIGNATURE:
        contentType = dict_md5_type[md5]
        exportFolder = outputPath.joinpath(rev).joinpath(contentType)
        exportFolder.mkdir(parents=True, exist_ok=True)
        exportFolder.joinpath(f"{name}.unity3d").write_bytes(buff)

        with lock:
            countCurrent = countCurrent + 1
        ratio = f"({countCurrent}/{countTotal})"
        logger.info(f'{ratio} Assetbundle "{name}.unity3d" is not obfuscated')
        return

    unityFS = __cryptByString(
        buff,
        dict_md5_name[md5],
        offset,
        streamPos,
        headerLength,
    )

    if len(unityFS) > 0 and unityFS[0:5] == UNITY_SIGNATURE:
        contentType = dict_md5_type[md5]
        exportFolder = Path(outputPath).joinpath(rev).joinpath(contentType)
        exportFolder.mkdir(parents=True, exist_ok=True)
        flag = exportFolder.joinpath(name + ".unity3d").write_bytes(unityFS)

        if flag:
            with lock:
                countCurrent += 1
            ratio = f"({countCurrent}/{countTotal})"
            logger.info(f'$S{ratio} Assetbundle "{name}.unity3d" is unobfuscated')

        else:
            with lock:
                countError += 1
                countCurrent += 1
            ratio = f"({countCurrent}/{countTotal})"
            logger.error(f'$S{ratio} Failed to write "{name}.unity3d"')

    else:
        with lock:
            countError += 1
            countCurrent += 1
        ratio = f"({countCurrent}/{countTotal})"
        logger.error(f'$S{ratio} Failed to unobfuscate "{name}.unity3d"')


def Unobfuscate(jsonDB: dict, game: Game, assetsDir: str) -> bool:
    __inputDirectory = str(assetsDir) if assetsDir else os.path.join(ENV, game.name, "Assets")
    __outputPath = os.path.join(ENV, game.name, "UnobfuscateAssets")

    if not os.path.isdir(__inputDirectory):
        logger.error(f'Folder "{__inputDirectory}" does not exist...')
        return False

    assetList: list = jsonDB["assetBundleList"]
    dict_md5_name = {item["md5"]: item["name"] for item in assetList}
    dict_md5_type = {item["md5"]: item["type"] for item in assetList}

    contents = Path(__inputDirectory).glob("**/*")
    rev = str(jsonDB["revision"])
    exportRoot = Path(__outputPath).joinpath(rev)

    filePaths = []
    skipped = 0
    for path in contents:
        md5 = path.name
        if md5 not in dict_md5_name or not path.is_file():
            continue
        dest = exportRoot.joinpath(dict_md5_type[md5]).joinpath(f"{dict_md5_name[md5]}.unity3d")
        if dest.exists():
            skipped += 1
            continue
        filePaths.append(path)

    if skipped > 0:
        logger.info(f"Skipped {skipped} assetbundle(s) that are already unobfuscated")

    global countCurrent, countError, countTotal
    countCurrent = 0
    countError = 0
    countTotal = len(filePaths)

    executor = ThreadPoolExecutor(max_workers=CPU_THREADS)

    outputPath = Path(__outputPath)

    allTasks = [
        executor.submit(
            __unobfuscate,
            path,
            outputPath,
            dict_md5_name,
            dict_md5_type,
            jsonDB,
        )
        for path in filePaths
    ]

    wait(allTasks, return_when=ALL_COMPLETED)

    logger.info(f"Unobfuscation finished with {countError} error(s)")
    return True


def RenameAll(jsonDB: dict, game: Game, assetsDir: str) -> bool:
    __inputDirectory = str(assetsDir) if assetsDir else os.path.join(ENV, game.name, "Assets")
    __outputPath = os.path.join(ENV, game.name, "UnobfuscateAssets")

    if not os.path.isdir(__inputDirectory):
        logger.error(f'Folder "{__inputDirectory}" does not exist...')
        return False

    resourceList: list = jsonDB["resourceList"]
    dict_md5_name = {item["md5"]: item["name"] for item in resourceList}
    dict_md5_type = {item["md5"]: item["type"] for item in resourceList}

    contents = Path(__inputDirectory).glob("**/*")
    rev = str(jsonDB["revision"])
    exportRoot = Path(__outputPath).joinpath(rev)

    filePaths = []
    skipped = 0
    for path in contents:
        md5 = path.name
        if md5 not in dict_md5_name or not path.is_file():
            continue
        if exportRoot.joinpath(dict_md5_type[md5]).joinpath(dict_md5_name[md5]).exists():
            skipped += 1
            continue
        filePaths.append(path)

    if skipped > 0:
        logger.info(f"Skipped {skipped} resource(s) that are already renamed")

    countTotal = len(filePaths)

    for t in {dict_md5_type[p.name] for p in filePaths}:
        exportRoot.joinpath(t).mkdir(parents=True, exist_ok=True)

    for current, path in enumerate(filePaths):
        md5 = path.name
        name = dict_md5_name[md5]
        _type = dict_md5_type[md5]

        exportRoot.joinpath(_type).joinpath(name).write_bytes(path.read_bytes())

        logger.info(f'$S({current + 1}/{countTotal}) Resource "{name}" renamed')

    logger.info("Rename finished")
    return True


def PruneAssets(jsonDB: dict, game: Game) -> bool:
    __inputDirectory = os.path.join(ENV, game.name, "Assets")

    if not os.path.isdir(__inputDirectory):
        logger.error(f'Folder "{__inputDirectory}" does not exist...')
        return False

    md5s: set[str] = {item["md5"] for item in jsonDB["assetBundleList"]}
    md5s.update(item["md5"] for item in jsonDB["resourceList"])

    removed = 0
    for path in Path(__inputDirectory).glob("**/*"):
        if MD5_PATTERN.match(path.name) and path.is_file() and path.name not in md5s:
            path.unlink()
            removed += 1

    logger.info(f"Pruned {removed} obsolete file(s) from Assets")
    return True


@lru_cache(maxsize=4096)
def __stringToMaskBytes(maskStr: str, maskStrLen: int, bytesLen: int) -> bytes:
    maskBytes = bytearray(bytesLen)

    if maskStrLen >= 1:
        i = 0
        j = 0
        k = bytesLen - 1
        while maskStrLen != j:
            charJ = ord(maskStr[j])
            j += 1
            maskBytes[i] = charJ
            i += 2
            charJ = ~charJ & 0xFF
            maskBytes[k] = charJ
            k -= 2

    if bytesLen >= 1:
        l = bytesLen
        v13 = 0x9B
        m = bytesLen
        pointer = 0
        while m:
            v16 = maskBytes[pointer]
            pointer += 1
            m -= 1
            v13 = (((v13 & 1) << 7) | (v13 >> 1)) ^ v16
        b = 0
        while l:
            l -= 1
            maskBytes[b] ^= v13
            b += 1

    return bytes(maskBytes)


def __cryptByString(
    input: bytes,
    maskString: str,
    offset: int,
    streamPos: int,
    headerLength: int,
) -> bytes:
    maskStringLength = len(maskString)
    bytesLength = maskStringLength << 1

    buffer = bytearray(input)
    maskBytes = __stringToMaskBytes(maskString, maskStringLength, bytesLength)

    i = 0
    while streamPos + i < headerLength:
        buffer[offset + i] ^= maskBytes[(streamPos + i) % bytesLength]
        i += 1

    return bytes(buffer)

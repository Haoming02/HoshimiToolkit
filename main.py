from src.options import DiffMode, Game, WorkMode
from src.parser import parse


def main(work: WorkMode, diff: DiffMode, game: Game, assets: str):
    from src.ManifestDecryptor import Decrypt

    jsonDB, fullDB, status = Decrypt(diff, game)
    if status is False:
        return

    if work == WorkMode.remote:
        from src.AssetsDownloader import DownloadAll

        DownloadAll(jsonDB, game)

    from src.MaskedHeaderStream import PruneAssets, RenameAll, Unobfuscate

    if not Unobfuscate(jsonDB, game, assets):
        return

    if not RenameAll(jsonDB, game, assets):
        return

    if assets is None and not PruneAssets(fullDB, game):
        return

    from src.logging import logger

    logger.info("$SAll operations are done!")


if __name__ == "__main__":
    work, diff, game, assets = parse()
    main(work, diff, game, assets)

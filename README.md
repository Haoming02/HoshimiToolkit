<h2 align="center">Hoshimi Toolkit</h2>
<p align="center">A series of dark magics for certain Unity games ⛦ ⚝ 🟊 🟉</p>

### Getting Started

1. Install [uv](https://github.com/astral-sh/uv)
2. Run the `user-setup.bat` file

### How to Use

##### Download

1. Obtain the `octocacheevai` file from `/data/data/com.dev.game/files/octo/pdb/foo/bar`
2. Place the `octocacheevai` file under the `EncryptedCache` folder of the respective game
3. Change the [arguments](#commandline-arguments) in `user-download.bat`
4. Change the [settings](#options) in `src/options.py`
5. Run the `user-download.bat` file

> [!Note]
> Obsolete assets from older versions are automatically deleted

##### Extract Image

1. Change the [arguments](#commandline-arguments) in `user-image.bat`
2. Run the `user-image.bat` file

##### Extract Audio

1. Change the [arguments](#commandline-arguments) in `user-audio.bat`
2. Run the `user-audio.bat` file

### Commandline Arguments

> You can also use **--help** to get the documents

<ins>Work Mode</ins>

- **--remote:** download assets from the game server
- **--local:** only process files placed inside the `Assets` folder
- **--assets \<path-to-folder\>:** decrypt assets already on disk from the game installation folder (**e.g.** `C:\...\<game>\octo\v1\foo`)

<ins>Diff Mode</ins>

- **--diff:** only download and process new assets
- **--all:** always download and process everything again

<ins>Game</ins>

- **--ipr:** Idoly Pride *(JP Server)*
- **--gakumas:** Gakuen Idolmaster

### Options

- **CPU_THREADS:** how many processes in parallel

> **default:** half of available CPU threads

- **MAX_RETRY:** how many retries before a download is considered failed

> **default:** `5`

- **OPTIMIZE:** save a more compressed image

> **default:** `False`

- **LOSSLESS:** use only lossless algorithm

> **default:** `False`

- **FORMAT:** `jpg` / `png` / `webp`

> **default:** `png`

- **FILTER:** a [regular expression](https://regexr.com/) to filter the assets to download
    - <b><ins>Examples</ins></b>
        - `r".*img.*"` only downloads images
        - `r".*"` simply downloads everything

> **default:** `r"(.*(img|sud).*)"` downloads images and audios

### Resize

By default only specific images with known dimensions are extracted. If you simply want to extract every single image (without resizing), change the `resize.py` script as follow:

```py
RESOLUTION: dict[re.Pattern, tuple[int, int, int | None] | None] = {
    re.compile(r".*"): (None, None, None)
}
```

---

### Code of Conduct
- Refrain from spoiling unreleased contents
- Take responsibilities yourself for any consequences
- Use them at your own risk

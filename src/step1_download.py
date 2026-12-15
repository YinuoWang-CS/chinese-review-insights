"""Step 1: download the public review dataset (about 4 MB zipped) into data/raw/."""

import io
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402


def main():
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    if config.RAW_CSV.exists():
        print(f"Already downloaded: {config.RAW_CSV}")
        return
    print(f"Downloading {config.DATA_URL}")
    with urllib.request.urlopen(config.DATA_URL) as response:
        payload = response.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        archive.extract(config.RAW_CSV.name, config.RAW_DIR)
    print(f"Saved {config.RAW_CSV}")


if __name__ == "__main__":
    main()

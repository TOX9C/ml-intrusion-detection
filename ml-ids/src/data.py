"""Download and load the UNSW-NB15 official train/test split.

Every teammate runs the same code and gets the same files, verified the same way.
Run from the project root:  python -m src.data
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "unsw"

# The Nir-J mirror has the files the right way round. The jamshaid120 mirror has
# train/test SWAPPED (checked 2026-11-24 by counting rows) - do not use its split files.
_MIRROR = "https://raw.githubusercontent.com/Nir-J/ML-Projects/master/UNSW-Network_Packet_Classification"
_FEATURES_URL = (
    "https://media.githubusercontent.com/media/jamshaid120/"
    "UNSW_NB15-Complete-dataset/main/NUSW-NB15_features.csv"
)

FILES = {
    "train": f"{_MIRROR}/UNSW_NB15_training-set.csv",
    "test": f"{_MIRROR}/UNSW_NB15_testing-set.csv",
    "features": _FEATURES_URL,
}

# Official per-class counts (UNSW-NB15 page / Zoghi & Serpen 2021). If a download
# doesn't match these exactly, it is the wrong file, a swapped file, or corrupted.
EXPECTED_COUNTS = {
    "train": {
        "Normal": 56000, "Generic": 40000, "Exploits": 33393, "Fuzzers": 18184,
        "DoS": 12264, "Reconnaissance": 10491, "Analysis": 2000, "Backdoor": 1746,
        "Shellcode": 1133, "Worms": 130,
    },
    "test": {
        "Normal": 37000, "Generic": 18871, "Exploits": 11132, "Fuzzers": 6062,
        "DoS": 4089, "Reconnaissance": 3496, "Analysis": 677, "Backdoor": 583,
        "Shellcode": 378, "Worms": 44,
    },
}

TARGET_MULTI = "attack_cat"  # 10 classes: Normal + 9 attack families
TARGET_BINARY = "label"      # 0 = normal, 1 = attack
CATEGORICAL = ["proto", "service", "state"]


def download(force: bool = False) -> dict[str, Path]:
    """Download the three files into data/raw/unsw/ (skips files already present)."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, url in FILES.items():
        dest = RAW_DIR / Path(url).name
        if force or not dest.exists():
            print(f"downloading {dest.name} ...")
            tmp = dest.with_suffix(".part")
            urllib.request.urlretrieve(url, tmp)
            tmp.rename(dest)  # only a complete download gets the real name
        paths[name] = dest
    return paths


def load_split(which: str) -> pd.DataFrame:
    """Load 'train' or 'test' as a DataFrame and verify it is the right file."""
    if which not in ("train", "test"):
        raise ValueError(f"which must be 'train' or 'test', got {which!r}")
    path = RAW_DIR / Path(FILES[which]).name
    if not path.exists():
        raise FileNotFoundError(f"{path} missing - run `python -m src.data` first")
    # utf-8-sig removes an invisible BOM character at the start of the file;
    # without it the first column is named '﻿id' instead of 'id'.
    df = pd.read_csv(path, encoding="utf-8-sig")
    verify_counts(df, which)
    return df


def verify_counts(df: pd.DataFrame, which: str) -> None:
    """Raise if per-class counts differ from the official split."""
    actual = df[TARGET_MULTI].value_counts().to_dict()
    expected = EXPECTED_COUNTS[which]
    if actual != expected:
        raise ValueError(
            f"{which} split does not match the official counts.\n"
            f"expected {expected}\nactual   {actual}\n"
            "Wrong or swapped file? Delete data/raw/unsw/ and re-download."
        )


def load_feature_descriptions() -> pd.DataFrame:
    """The official table of what each column means (name, type, description)."""
    path = RAW_DIR / Path(FILES["features"]).name
    df = pd.read_csv(path, encoding="latin-1")
    df.columns = [c.strip() for c in df.columns]
    return df


if __name__ == "__main__":
    download()
    for split in ("train", "test"):
        frame = load_split(split)
        print(f"{split}: {frame.shape[0]:,} rows x {frame.shape[1]} columns - counts verified")

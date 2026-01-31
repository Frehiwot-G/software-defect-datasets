# # scripts/download_and_convert.py

# scripts/download_and_convert.py

import requests
import zipfile
import shutil
from pathlib import Path
from datasets_config import DATASETS
from arff_to_csv import convert_arff_to_csv

BASE_DATA_DIR = Path("./data")
TEMP_DIR = Path("./temp")


def download_file(url, dest):
    response = requests.get(url)
    response.raise_for_status()
    with open(dest, "wb") as f:
        f.write(response.content)


def handle_file(file_path, dataset_name, group):
    group_dir = BASE_DATA_DIR / group
    group_dir.mkdir(parents=True, exist_ok=True)

    ext = file_path.suffix.lower()
    final_csv = group_dir / f"{dataset_name}.csv"

    if ext == ".arff":
        print(f"🔄 Converting {file_path.name} → CSV")
        convert_arff_to_csv(file_path, final_csv)

    elif ext == ".csv":
        print(f"✅ CSV found: {file_path.name}")
        shutil.copy(file_path, final_csv)

    else:
        print(f"⚠️ Skipping unsupported file: {file_path.name}")


def process_zip(zip_path, dataset_name, group):
    extract_dir = TEMP_DIR / dataset_name
    extract_dir.mkdir(parents=True, exist_ok=True)

    print(f"📦 Extracting {zip_path.name}")
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(extract_dir)

    for file in extract_dir.rglob("*"):
        if file.suffix.lower() in [".arff", ".csv"]:
            handle_file(file, dataset_name, group)
            break  # assume one dataset per zip

    shutil.rmtree(extract_dir)


def detect_file_type(filename: str):
    fname = filename.lower()

    if fname.endswith(".zip"):
        return "zip"
    if ".arff" in fname:
        return "arff"
    if fname.endswith(".csv"):
        return "csv"

    return "unknown"

def process_dataset(name, url, group):
    TEMP_DIR.mkdir(exist_ok=True)

    filename = url.split("/")[-1]
    file_type = detect_file_type(filename)
    temp_file = TEMP_DIR / filename

    print(f"\n⬇️  Downloading {name} ({group})")
    download_file(url, temp_file)

    if file_type == "zip":
        process_zip(temp_file, name, group)
        temp_file.unlink()

    elif file_type == "arff":
        # normalize filename
        arff_path = TEMP_DIR / f"{name}.arff"
        temp_file.rename(arff_path)
        handle_file(arff_path, name, group)
        arff_path.unlink()

    elif file_type == "csv":
        handle_file(temp_file, name, group)
        temp_file.unlink()

    else:
        raise ValueError(f"Unsupported file type: {filename}")

def main():
    for group, datasets in DATASETS.items():
        print(f"\n{'=' * 60}")
        print(f"PROCESSING GROUP: {group}")
        print(f"{'=' * 60}")

        for name, meta in datasets.items():
            process_dataset(name, meta["url"], group)


if __name__ == "__main__":
    main()




# import requests
# from pathlib import Path
# from datasets_config import DATASETS
# from arff_to_csv import convert_arff_to_csv

# BASE_DATA_DIR = Path("../data")


# def download_file(url, dest):
#     response = requests.get(url)
#     response.raise_for_status()
#     with open(dest, "wb") as f:
#         f.write(response.content)


# def process_dataset(name, url, group):
#     group_dir = BASE_DATA_DIR / group
#     group_dir.mkdir(parents=True, exist_ok=True)

#     ext = url.split(".")[-1].lower()
#     temp_file = group_dir / f"{name}.{ext}"
#     final_csv = group_dir / f"{name}.csv"

#     print(f"\n⬇️  Downloading {name} ({group})")
#     download_file(url, temp_file)

#     if ext == "arff":
#         print(f"🔄 Converting {name}.arff → CSV")
#         convert_arff_to_csv(temp_file, final_csv)
#         temp_file.unlink()

#     elif ext == "csv":
#         print(f"✅ CSV already provided for {name}")
#         temp_file.rename(final_csv)

#     else:
#         raise ValueError(f"Unsupported file type: .{ext}")

#     print(f"📁 Saved: {final_csv}")


# def main():
#     for group, datasets in DATASETS.items():
#         print(f"\n{'=' * 60}")
#         print(f"PROCESSING GROUP: {group}")
#         print(f"{'=' * 60}")

#         for name, meta in datasets.items():
#             process_dataset(name, meta["url"], group)


# if __name__ == "__main__":
#     main()

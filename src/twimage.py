#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download post images into per-source folders.

Reads CSV exports, takes the post URL (column 10) and the
pipe-separated image URLs (column 18), and saves each image as PNG
under ``output/<source>/``. Folder and file names derived from post
URLs must be anonymized before sharing; see ``rename_folder.py``.
Downloaded user images are not part of this repository.
"""

import argparse
import glob
import os
from csv import reader
from io import BytesIO

import requests
from PIL import Image


def save_image(image_path, image_url):
    """Download one image URL and save it as ``<image_path>.png``.

    Args:
        image_path (str): Destination path without extension.
        image_url (str): Image URL to download.
    """
    try:
        img_data = requests.get(image_url, timeout=30).content
        image = Image.open(BytesIO(img_data))
        image.save(image_path + ".png")
        image.close()
    except Exception:
        pass


def main():
    """Download images from every CSV in the input folder."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="./dataset",
                        help="Folder with CSV exports")
    parser.add_argument("-o", "--output", default="./output",
                        help="Folder receiving per-source image folders")
    args = parser.parse_args()
    os.makedirs(args.output, exist_ok=True)
    for file in glob.glob(os.path.join(args.input, "*.csv")):
        candidate = os.path.splitext(os.path.basename(file))[0]
        image_dir = os.path.join(args.output, candidate)
        os.makedirs(image_dir, exist_ok=True)
        with open(file, newline="", encoding="utf-8") as read_obj:
            csv_reader = reader(read_obj, delimiter=",")
            next(csv_reader, None)
            data = list(csv_reader)
        for row in data:
            post_url = row[9]
            image_name = post_url.split("/")[-1]
            images = row[17].split("|")
            for index, image_url in enumerate(images):
                if len(image_url) > 1:
                    save_image(
                        os.path.join(image_dir, f"{image_name}_{index}"),
                        image_url,
                    )


if __name__ == "__main__":
    main()

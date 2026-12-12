#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Select one representative image per anonymized subfolder.

Copies the first image of each subfolder into a flat folder, named
after the (already anonymized) subfolder, producing the image set
sent to Google Vision label detection.
"""

import argparse
import os
import shutil

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp")


def copy_one_image_per_subfolder(main_directory, new_directory):
    """Copy the first image of each subfolder to ``new_directory``.

    Args:
        main_directory (str): Folder with anonymized image subfolders.
        new_directory (str): Destination folder for selected images.
    """
    os.makedirs(new_directory, exist_ok=True)
    for subfolder in sorted(os.listdir(main_directory)):
        subfolder_path = os.path.join(main_directory, subfolder)
        if not os.path.isdir(subfolder_path):
            continue
        for filename in sorted(os.listdir(subfolder_path)):
            if filename.lower().endswith(IMAGE_EXTENSIONS):
                source = os.path.join(subfolder_path, filename)
                destination = os.path.join(
                    new_directory,
                    subfolder + os.path.splitext(filename)[1],
                )
                shutil.copy(source, destination)
                break


def main():
    """Run the image selection from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="./vape_folders/")
    parser.add_argument("-o", "--output", default="vape_vision")
    args = parser.parse_args()
    copy_one_image_per_subfolder(args.input, args.output)


if __name__ == "__main__":
    main()

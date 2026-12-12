#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rename image subfolders to sequential numbers.

Anonymization step used before image analysis: folder names that
could identify a source account are replaced by ``1``, ``2``, ...
so downstream Vision reports carry no usernames.
"""

import argparse
import os


def rename_folders_sequentially(directory):
    """Rename each subfolder of ``directory`` to a sequential number.

    Args:
        directory (str): Folder whose subfolders are anonymized.
    """
    index = 1
    for name in sorted(os.listdir(directory)):
        full_path = os.path.join(directory, name)
        if os.path.isdir(full_path):
            os.rename(full_path, os.path.join(directory, str(index)))
            index += 1


def main():
    """Run the anonymizing rename from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="./vape_folders/")
    args = parser.parse_args()
    rename_folders_sequentially(args.input)


if __name__ == "__main__":
    main()

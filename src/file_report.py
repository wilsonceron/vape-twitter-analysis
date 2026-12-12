#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Report how many files each anonymized image subfolder holds.

Writes a two-column CSV (subfolder, file count). Subfolder names
are the sequential numbers produced by ``rename_folder.py``, so the
report carries no usernames.
"""

import argparse
import csv
import os


def generate_file_count_report(root_directory, output_file):
    """Write per-subfolder file counts to a CSV.

    Args:
        root_directory (str): Folder with anonymized subfolders.
        output_file (str): Destination CSV path.
    """
    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Subdirectory", "File count"])
        for item in sorted(os.listdir(root_directory)):
            item_path = os.path.join(root_directory, item)
            if os.path.isdir(item_path):
                count = len([
                    name for name in os.listdir(item_path)
                    if os.path.isfile(os.path.join(item_path, name))
                ])
                writer.writerow([item, count])


def main():
    """Run the file-count report from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="./vape_folders/")
    parser.add_argument("-o", "--output",
                        default="./relatorio_quantidade_arquivos.csv")
    args = parser.parse_args()
    generate_file_count_report(args.input, args.output)


if __name__ == "__main__":
    main()

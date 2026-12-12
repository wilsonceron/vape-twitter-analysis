#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep only Google Vision labels whose maximum score exceeds 0.7.

Reads the image-by-label matrix produced from the Vision report and
writes a reduced matrix with the identifier column plus the labels
that pass the confidence threshold used in the study.
"""

import argparse

import pandas as pd


def filter_labels(input_path, output_path, threshold=0.7):
    """Filter label columns by maximum score and save the result.

    Args:
        input_path (str): CSV with an identifier column followed by label scores.
        output_path (str): Destination CSV for the filtered matrix.
        threshold (float): Keep labels whose maximum score is above this value.
    """
    df = pd.read_csv(input_path)
    identifiers = df.iloc[:, 0]
    scores = df.iloc[:, 1:].apply(pd.to_numeric, errors="coerce")
    kept = scores.columns[scores.max(axis=0) > threshold]
    filtered = pd.concat([identifiers, scores[kept]], axis=1)
    filtered.to_csv(output_path, index=False)
    return filtered


def main():
    """Run the label filter from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="vape_vision_report.csv")
    parser.add_argument("-o", "--output", default="vape_vision_report_filtrado.csv")
    parser.add_argument("-t", "--threshold", type=float, default=0.7)
    args = parser.parse_args()
    filter_labels(args.input, args.output, args.threshold)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Word cloud of frequent Google Vision labels above a threshold.

Counts, per label, in how many images the Vision score exceeded 0.7
(the study's confidence cut) and renders those frequencies as a
word cloud.
"""

import argparse

import matplotlib.pyplot as plt
import pandas as pd
from wordcloud import WordCloud


def label_frequencies(input_path: str, threshold: float = 0.7) -> "pd.Series":
    """Count images per label above the confidence threshold.

    Args:
        input_path (str): Vision label matrix CSV with a ``file_name`` column.
        threshold (float): Minimum label score counted as present.

    Returns:
        pandas.Series: Label frequencies sorted in descending order.
    """
    data = pd.read_csv(input_path)
    features = data.drop(columns=["file_name"], errors="ignore")
    features = features.apply(pd.to_numeric, errors="coerce")
    return (features > threshold).sum().sort_values(ascending=False)


def main():
    """Render the label word cloud from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="vape_vision_report.csv")
    parser.add_argument("-o", "--output", default="vision_labels_wordcloud.png")
    parser.add_argument("-t", "--threshold", type=float, default=0.7)
    args = parser.parse_args()

    frequencies = label_frequencies(args.input, args.threshold)
    frequencies = frequencies[frequencies > 0]
    wordcloud = WordCloud(
        width=800, height=400, background_color="white"
    ).generate_from_frequencies(frequencies)
    plt.figure(figsize=(15, 10))
    plt.imshow(wordcloud, interpolation="bilinear")
    plt.axis("off")
    plt.savefig(args.output, dpi=300, bbox_inches="tight")


if __name__ == "__main__":
    main()

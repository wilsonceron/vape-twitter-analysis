#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bar chart of tweets per day from an aggregated CSV.

The input is an aggregate with ``Date`` (``YYYY/MM/DD``) and ``Tweet``
columns, as produced from the study dataset. No raw tweets are needed.
"""

import argparse

import matplotlib.pyplot as plt
import pandas as pd


def plot_tweets_per_day(input_path, output_path):
    """Plot daily tweet counts and save the figure.

    Args:
        input_path (str): Aggregated CSV with ``Date`` and ``Tweet`` columns.
        output_path (str): Destination PNG file.
    """
    df = pd.read_csv(input_path)
    df["Date"] = pd.to_datetime(df["Date"], format="%Y/%m/%d")
    plt.bar(df["Date"], df["Tweet"], align="center", alpha=0.5)
    plt.xlabel("Date")
    plt.ylabel("Tweets")
    plt.title("Tweets per day")
    plt.grid(True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def main():
    """Run the daily-count chart from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", default="./dataset/vape_info.csv")
    parser.add_argument("-o", "--output", default="tweetsXdias.png")
    args = parser.parse_args()
    plot_tweets_per_day(args.input, args.output)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Synthetic mini-example: no real tweets, users or external APIs.

Fictional posts illustrate the three aggregate views of the study:
daily volume, hashtag counts, shared-link class shares and Vision
label frequencies above 0.7.
"""

from collections import Counter

POSTS = [
    ("2022-08-31", "pod novo #vape https://social.example/post"),
    ("2022-09-01", "proibicao do vape #vape #saude https://news.example/materia"),
    ("2022-09-01", "promocao de pod #vape https://shop.example/pod"),
    ("2022-09-01", "foto do setup #vape"),
    ("2022-09-02", "debate sobre cigarro eletronico #saude"),
]

DOMAIN_CLASS = {
    "social.example": "Social Networks",
    "news.example": "Media",
    "shop.example": "Shopping",
}

VISION_LABELS = [
    {"Vaping": 0.95, "Smoke": 0.81, "Product": 0.62},
    {"Vaping": 0.88, "Hand": 0.74},
    {"Person": 0.91, "Vaping": 0.55},
]


def main():
    """Print aggregate views over the fictional posts."""
    daily = Counter(day for day, _ in POSTS)
    hashtags = Counter(
        word[1:] for _, text in POSTS for word in text.split()
        if word.startswith("#")
    )
    classes = Counter()
    for _, text in POSTS:
        for word in text.split():
            if word.startswith("https://"):
                domain = word.split("/")[2]
                classes[DOMAIN_CLASS.get(domain, "Others")] += 1
    labels = Counter(
        label for image in VISION_LABELS
        for label, score in image.items() if score > 0.7
    )
    print("Posts per day:", dict(sorted(daily.items())))
    print("Hashtags:", dict(hashtags.most_common()))
    print("Link classes:", dict(classes))
    print("Vision labels > 0.7:", dict(labels.most_common()))


if __name__ == "__main__":
    main()

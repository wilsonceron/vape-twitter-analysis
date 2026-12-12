# Method

## Collection (external, not included)

Posts were collected in the original study with a third-party
scraping tool over a Nitter front-end, because official API access
was restricted. That collector is not the author's code, is **not**
part of this repository, and scraping around platform rules is
ethically gray. It is documented only as data provenance, not as a
recommended collection method.

## Exploratory analysis

Daily post counts (`graphics.py`) and hashtag/mention counting
(`mentions_hashtags.py`) over the collected corpus. Mention and
interaction data are documented only as anonymized aggregates; see
[Results](results.md).

## Link classification

`links_vape.py` extracts the first URL per post, unshortens short
links, resolves the registrable domain and classifies it in
priority order: Vaping, Questionable, Reliable Source, Drugs,
Social Networks, Games, Shopping, Advertising, Media, Others.

The domain lists derive from third-party blocklists
(SquidGuard-style) and curated sources. They are **not
redistributed** here for licensing and size reasons. Provide a
local folder with `--domain-lists` or `DOMAIN_LISTS_DIR`, using
subfolders such as `Media/`, `Health/`, `Social_Networks/`.
Missing lists are treated as empty and reported.

## Topic modeling

LSA over preprocessed posts: multilingual preprocessing
(`pre_processor.py`), TF-IDF with 1-3 grams, randomized SVD, top
terms per topic, plus a KMeans/UMAP cluster plot
(`lsa_single.py`).

## Image analysis

Google Cloud Vision `label_detection` in batch over the image
folder (`labels_googlevision.py`), producing an image-by-label
score matrix. Labels above **0.7** confidence were kept
(`filter.py`) and summarized as a word cloud (`worc.py`).
Credentials come only from `GOOGLE_APPLICATION_CREDENTIALS`.

## User protection

No usernames, user IDs, per-post URLs or interaction edges are
published. Hashtags appear only as aggregate counts, mentions and
networks only as anonymized statistics (node/edge counts and
weight distribution), and links only as aggregated domains and
class shares.

## Image pipeline organization

Images were downloaded per source (`twimage.py`), folders were
renamed to sequential numbers to anonymize sources
(`rename_folder.py`), one representative image per folder was
selected (`select_images.py`) and folder sizes were reported
(`file_report.py`): 351 anonymized folders, 2,484 files in that
report, median 2 files per folder. The per-folder report itself
is not published; only these aggregate numbers are documented.

Exploratory text statistics (`stats.py`: lexical diversity, top
words, word cloud, frequent-word correlation) were also used.

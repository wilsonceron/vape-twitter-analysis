# E-Cigarettes on Twitter: A Data-Driven Study

Analysis code from a specialization capstone in Data Science and Big
Data at PUC Minas, studying what Brazilian Twitter (now X) users
posted about e-cigarettes and vaping between 2018 and 2023.

**Documentation site:** https://wilsonceron.github.io/vape-twitter-analysis/

## Problem

Brazil debated banning e-cigarette sales while use grew fast. Social
media is where products are promoted and opinions form, so the study
asked: which themes, links and images circulated in Portuguese posts
about vapes, and who was driving the conversation?

## Data (aggregates only in this repository)

- **194,463 tweets** in Portuguese, 2018-2023, collected externally
  with a third-party scraping tool (see Limitations; the collector
  is not part of this repository).
- **12,283 shared links**, classified by domain category.
- **10,714 images**, labeled with the Google Cloud Vision API.

No raw tweets, user images, usernames or per-post URLs are published
here. Only aggregated results (`results/`) and a synthetic example.

## Method

1. Exploratory analysis: posts per day, hashtags, mentions and
   text statistics (`src/graphics.py`, `src/mentions_hashtags.py`,
   `src/stats.py`).
2. Link classification: unshorten URLs, resolve domains and classify
   against external domain lists (`src/links_vape.py`). The lists
   derive from third-party blocklists and curated sources and are
   **not redistributed** here for licensing and size reasons; point
   `--domain-lists` at a local copy.
3. Topic modeling: LSA (TF-IDF + randomized SVD) over preprocessed
   posts (`src/lsa_single.py`, `src/pre_processor.py`).
4. Image analysis: Google Vision label detection in batch, keeping
   labels above 0.7 confidence (`src/labels_googlevision.py`,
   `src/filter.py`, `src/worc.py`), after downloading and
   anonymizing image folders (`src/twimage.py`,
   `src/rename_folder.py`, `src/select_images.py`,
   `src/file_report.py`). Credentials come only from the
   `GOOGLE_APPLICATION_CREDENTIALS` environment variable.

## Findings

- Posting peaked on **2022-09-01**, around news of the Brazilian
  e-cigarette sales ban.
- Shared-link classes: Social Networks **56.72%**, Others 14.18%,
  Media 12.05%, Shopping 7.28%, **Vaping 7.07%**, Games 2.33%,
  Reliable Source 0.22%, Questionable 0.14%. Vape sites were a
  minority; social networks themselves worked as advertising.
- LSA topics revolved around *cigarro*, *pod*, *vape* and brands.
- Vision labels showed vaping-related objects dominating the images,
  more clearly than text topics revealed the visual content.
- Hashtags were noisy: entertainment and gaming tags mixed with
  vaping tags, a reminder that keyword collection brings noise.

Aggregated reference results are in [`results/`](results/README.md).

## Limitations

- Exploratory and descriptive capstone; the original text has no
  formal conclusion section and no tested hypothesis.
- Collection used a third-party scraper because official API access
  was restricted. That code is not mine, is not included, and
  scraping around platform rules is ethically gray; it is documented
  here only as provenance, not as a recommended method.
- Domain lists are external and not included, so link classification
  needs a local copy to rerun.
- Usernames, mentions and interaction edges are withheld to protect
  users; only anonymized aggregate statistics are documented.
- Google Vision is a ready-made cloud API: this is applied computer
  vision, not a trained vision model.

## Repository structure

```
src/        analysis scripts (links, LSA, Vision, charts, hashtags)
docs/       MkDocs documentation source
examples/   synthetic example, no real data or external API
results/    aggregated reference results (domains, shares, hashtags)
```

## Run the synthetic example

```bash
python examples/synthetic_example.py
```

It uses only the Python standard library and fictional data.

## Full pipeline

```bash
pip install -r requirements.txt
python src/graphics.py -i dataset/vape_info.csv
python src/mentions_hashtags.py -i posts.csv -o out/vape
python src/links_vape.py -i posts.csv -o out/vape_links --domain-lists data/domain_classes
python src/lsa_single.py -i posts.txt -o out/vape -t 10 -p True -l pt
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
python src/labels_googlevision.py -i images/ -o out/vape
python src/filter.py -i out/vape_vision_report.csv
python src/worc.py -i out/vape_vision_report.csv
```

## License

MIT. See [LICENSE](LICENSE).

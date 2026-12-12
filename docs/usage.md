# Usage

## Synthetic example

No real data and no external API:

```bash
python examples/synthetic_example.py
```

## Full pipeline

```bash
pip install -r requirements.txt
```

Daily chart from an aggregated CSV (`Date`, `Tweet`):

```bash
python src/graphics.py -i dataset/vape_info.csv -o tweetsXdias.png
```

Hashtags and mentions (user column 3, text column 4):

```bash
python src/mentions_hashtags.py -i posts.csv -o out/vape
```

Link classification (domain lists are external, not included):

```bash
python src/links_vape.py -i posts.csv -o out/vape_links \
  --domain-lists data/domain_classes
```

LSA topics:

```bash
python src/lsa_single.py -i posts.txt -o out/vape -t 10 -p True -l pt
```

Google Vision labels (credential only via environment):

```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
python src/labels_googlevision.py -i images/ -o out/vape
python src/filter.py -i out/vape_vision_report.csv
python src/worc.py -i out/vape_vision_report.csv
```

## Documentation site

```bash
pip install -r requirements-docs.txt
mkdocs serve
```

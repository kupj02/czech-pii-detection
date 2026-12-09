# czech-pii-detection

Code and data for the PII part of my master's thesis at CIIRC CTU: finding personal data in Czech business text (e-mails, invoices, contracts) before it is sent to a hosted LLM. Compares the regex detector of our e-mail assistant, fine-tuned encoders (RobeCzech, XLM-R base/large) and small LLMs with LoRA (Qwen3.5 0.8B/2B/4B, Gemma 4 E4B). GLiNER, OpenAI Privacy Filter and gpt-5-mini are there as reference points.

16 labels, 12 masked + 4 kept (IČO, company DIČ, var. symbol, invoice no.), see `piicz/labels.py`.

## data

- `data/v3` - final run. train/dev: Czech part of OpenPII (ai4privacy/pii-masking-openpii-1m, CC-BY-4.0) + documents generated from templates, with real companies from the MF open data (faktury.csv). test: 1000 OpenPII texts from the file not used for training + 600 generated docs in layouts and with names not used for training
- `data/external` - CNEC 2.0 test, WikiANN cs, Czech invoices from TomasFAV on HF (39 real, 120 rendered)
- `data/v1`, `data/v2` - pilot

`data/raw` is not in the repo, download the sources and rebuild with `piicz.build` / `piicz.external`.

## run

    uv sync --extra regex
    python -m piicz.build
    python -m piicz.external
    bash cluster/run_final.sh      # MetaCentrum, PBS, 79 GPU jobs
    python -m piicz.hybrid
    python -m piicz.report > runs/final-report.md

GLiNER and Privacy Filter run in a separate env (`gliner==0.2.30`, `opf` from github.com/openai/privacy-filter), selected with `PYTHON=` in `cluster/metacentrum.pbs`.

Results: `runs/final-report.md`

# results

### Test set, 1,600 documents (mean ± SD over 3 seeds for trained systems)

| System | F1 | Personal data leaked | Business IDs hidden | CPU s/doc |
|---|---|---|---|---|
| regex of the assistant | 0.258 | 69.2 % | 71.9 % | – |
| regex + check digits | 0.440 | 60.7 % | 50.3 % | – |
| GLiNER | 0.708 | 18.8 % | 0.2 % | 0.17 |
| OpenAI Privacy Filter | 0.415 | 26.2 % | 53.2 % | 2.45 |
| gpt-5-mini (hosted, reference) | 0.891 | 3.0 % | 0.0 % | – |
| Qwen3.5-0.8B untuned | 0.464 | 28.9 % | 35.4 % | – |
| Qwen3.5-0.8B, 5 examples | 0.594 | 34.0 % | 2.0 % | – |
| Qwen3.5-2B untuned | 0.589 | 25.6 % | 19.3 % | – |
| Qwen3.5-2B, 5 examples | 0.747 | 17.0 % | 3.3 % | – |
| Qwen3.5-4B untuned | 0.756 | 13.0 % | 14.7 % | – |
| Qwen3.5-4B, 5 examples | 0.840 | 9.0 % | 6.6 % | – |
| Gemma 4 E4B untuned | 0.770 | 31.3 % | 0.0 % | – |
| Gemma 4 E4B, 5 examples | 0.873 | 11.7 % | 0.0 % | – |
| Qwen3.5-0.8B + LoRA | 0.923 ± 0.003 | 1.3 % | 17.7 % | 35.04 |
| Qwen3.5-2B + LoRA | 0.960 ± 0.012 | 1.2 % | 6.0 % | 53.31 |
| Qwen3.5-4B + LoRA | 0.965 ± 0.008 | 0.5 % | 11.9 % | 87.14 |
| Gemma 4 E4B + LoRA | 0.977 ± 0.015 | 0.2 % | 7.9 % | 104.12 |
| RobeCzech | 0.925 ± 0.005 | 0.9 % | 17.1 % | 0.18 |
| XLM-R base | 0.931 ± 0.016 | 2.8 % | 10.9 % | 0.23 |
| XLM-R large | 0.956 ± 0.006 | 1.5 % | 7.5 % | 0.36 |
| Gemma 4 E4B + LoRA + check digits | 0.980 ± 0.009 | 0.2 % | 7.9 % | – |
| XLM-R large + check digits | 0.964 ± 0.006 | 1.5 % | 7.5 % | – |

### Labelled training documents vs. F1 on the test set

| Documents | Qwen3.5-2B + LoRA | XLM-R large | RobeCzech |
|---|---|---|---|
| 200 | 0.936 ± 0.018 | 0.940 ± 0.006 | 0.856 ± 0.016 |
| 1,000 | 0.958 ± 0.004 | 0.964 ± 0.006 | 0.916 ± 0.012 |
| 5,000 | 0.958 ± 0.005 | 0.956 ± 0.001 | 0.927 ± 0.016 |
| 11,845 (all) | 0.960 ± 0.012 | 0.956 ± 0.006 | 0.925 ± 0.005 |

### Text unlike the training data: F1 / personal data leaked (accounts on invoices, names in sentences)

| System | Real invoices (39) | OCR invoices (120) | CNEC sentences (899) | WikiANN (2,000) |
|---|---|---|---|---|
| GLiNER | 0.43 / 24.4 % | 0.27 / 82.3 % | 0.75 / 7.4 % | 0.81 / 9.8 % |
| gpt-5-mini (hosted, reference) | 0.83 / 2.2 % | 0.87 / 3.8 % | 0.88 / 9.6 % | 0.90 / 5.6 % |
| Qwen3.5-0.8B + LoRA | 0.63 / 40.7 % | 0.19 / 40.3 % | 0.63 / 21.4 % | 0.66 / 15.8 % |
| Qwen3.5-2B + LoRA | 0.67 / 36.3 % | 0.34 / 31.9 % | 0.67 / 19.6 % | 0.72 / 14.5 % |
| Qwen3.5-4B + LoRA | 0.78 / 44.4 % | 0.45 / 22.2 % | 0.72 / 17.2 % | 0.72 / 13.8 % |
| Gemma 4 E4B + LoRA | 0.71 / 36.3 % | 0.41 / 23.8 % | 0.72 / 19.6 % | 0.73 / 14.7 % |
| RobeCzech | 0.54 / 22.2 % | 0.08 / 13.8 % | 0.66 / 26.8 % | 0.65 / 18.9 % |
| XLM-R large | 0.72 / 9.6 % | 0.31 / 17.6 % | 0.61 / 33.5 % | 0.65 / 31.8 % |
| Gemma 4 E4B + LoRA + check digits | 0.80 / 7.4 % | 0.42 / 23.8 % | 0.72 / 19.6 % | 0.73 / 14.7 % |
| XLM-R large + check digits | 0.74 / 8.1 % | 0.32 / 17.6 % | 0.61 / 33.5 % | 0.65 / 31.8 % |
| Qwen3.5-2B + LoRA, trained with CNEC | 0.59 / 57.8 % | 0.21 / 40.7 % | 0.87 / 9.3 % | 0.89 / 7.0 % |
| RobeCzech, trained with CNEC | 0.61 / 34.1 % | 0.14 / 29.6 % | 0.90 / 4.5 % | 0.78 / 13.8 % |
| XLM-R large, trained with CNEC | 0.70 / 17.8 % | 0.32 / 25.1 % | 0.89 / 7.3 % | 0.80 / 16.5 % |

Leaked: mentions of personal data with any character left visible. Business IDs hidden: IČO, company DIČ, variable symbol or invoice number masked by mistake. CPU: 8 cores of an AMD EPYC 9474F, one document at a time. Full tables in runs/final-report.md.

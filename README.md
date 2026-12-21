\# Azure SLA Document Intelligence — Reliability TPM \& LLM Evaluation Pipeline



A production-style document intelligence pipeline that parses Microsoft's public monthly \*\*Service Level Agreements (SLA) for Online Services\*\*, extracts structured uptime commitments and service credit tiers using Pydantic schemas, benchmarks small vs. frontier LLMs on precision/recall/latency/cost, and enforces \*\*SLI/SLO-driven model routing and error budgets\*\*.



!\[Benchmark Comparison](results/chart.png)



\---



\## Problem

Enterprise cloud reliability teams track SLA commitments across 100+ Azure services, multi-zone configurations, and monthly licensing updates. Manually auditing 115+ page SLA documents is error-prone, while naive LLM extraction suffers from silent numeric hallucinations and context-window bleeding—proving that \*\*"accuracy" alone is not an operational SLO\*\*.



\## What I Built

1\. \*\*Document Parser (`src/parse.py`):\*\* Converts Microsoft's public SLA documents into structured Markdown via \*\*Docling\*\*, slicing sections strictly at service headings (`#### Service Name`) to eliminate cross-service context bleed.

2\. \*\*Abstention-First Schema (`src/schema.py`):\*\* Enforces strict \*\*Pydantic\*\* structured outputs with nullable fields (`null` = abstain, never guess).

3\. \*\*25-Service Ground Truth (`data/labels/labels.csv`):\*\* Hand-labeled 25 Azure services (175 numeric fields + metadata) from the December 1, 2026 edition, covering AI/Foundry services, multi-AZ compute, 5-decimal SQL SLAs (`99.995%`), and `100%` DNS edge cases.

4\. \*\*TPM Evaluation Harness (`src/evaluate.py`):\*\* Measures per-field precision, recall, correct-abstention rate, p50/p95 latency, and cost per correct field across `gpt-4o-mini` and `gpt-4o`.

5\. \*\*Reliability Architecture (`docs/design.md`):\*\* Defines per-model SLIs/SLOs, external SLA margins, burn-rate alert policies, canary rollout gates, and automated confidence-based model routing.

6\. \*\*Edition Diff \& Serving (`src/diff\_editions.py`, `src/store.py`, `src/main.py`):\*\* Detects SLA updates between Nov 17 and Dec 1, 2026 editions, persists structured commitments in \*\*DuckDB\*\*, and exposes a \*\*FastAPI\*\* service with live routing.



\---



\## Architecture

```text

Microsoft SLA (.docx/.pdf)

&#x20;      │

&#x20;      ▼  \[src/parse.py — Docling]

Structured Markdown (Heading-Bounded Slices)

&#x20;      │

&#x20;      ▼  \[src/main.py — Confidence Router]

&#x20; ┌────┴────────────────────────────┐

&#x20; │ Single-Table Section (68%)      │ Multi-Table / Ambiguous (32%)

&#x20; ▼                                 ▼

gpt-4o-mini (\\$0.00021/doc)        gpt-4o (\\$0.00354/doc)

&#x20; │                                 │

&#x20; └────► \[Self-Consistency Check] ──┘

&#x20;                │

&#x20;                ▼  \[src/schema.py — Pydantic SlaCommitment]

&#x20;        DuckDB (results/sla.duckdb) \& FastAPI (/services, /extract)

```



\---



\## Benchmark Results (25 Azure Services, 175 Numeric Fields)



| Metric | `gpt-4o-mini` | `gpt-4o` | Engineering Takeaway |

| :--- | :---: | :---: | :--- |

| \*\*Overall Numeric Precision\*\* | \*\*91.2%\*\* (`0.912`) | \*\*96.4%\*\* (`0.964`) | Frontier resolves multi-tier table ambiguity |

| \*\*Overall Numeric Recall\*\* | \*\*91.2%\*\* (`0.912`) | \*\*96.4%\*\* (`0.964`) | Zero missed fields on single-tier services |

| \*\*`uptime\_commitment\_percent` Precision\*\* | 64.0% (`0.640`) | \*\*88.0%\*\* (`0.880`) | Primary failure mode on multi-AZ/multi-tier tables |

| \*\*Credit Tiers 1–3 Precision\*\* | \*\*97.3%\*\* | \*\*98.7%\*\* | `100%` precision on Tiers 2 \& 3 for both models |

| \*\*Correct Abstention Rate\*\* | \*\*100%\*\* (`38/38`) | \*\*100%\*\* (`38/38`) | Zero hallucinated credit tiers across 38 blank fields |

| \*\*Latency (p50 / p95)\*\* | 1.72s / 3.46s | \*\*1.43s / 2.01s\*\* | Frontier achieved 42% lower p95 tail latency |

| \*\*Total Cost (25 Services)\*\* | \*\*$0.00525\*\* | $0.08843 | `gpt-4o-mini` is \*\*16.8x cheaper\*\* |

| \*\*Cost per Correct Field\*\* | \*\*$0.000042\*\* | $0.000670 | Hybrid routing cuts cost \~65% while holding >=95% precision |



\---



\## Reliability Design Summary

Full specification in \[`docs/design.md`](docs/design.md):

\* \*\*Internal SLO vs. External SLA:\*\* Internal pipeline SLO set at `96.0%` precision / `99.5%` availability; external SLA set at `92.0%` precision / `99.0%` availability (4.0% precision buffer + 0.5% availability buffer).

\* \*\*Routing Policy:\*\* Default to `gpt-4o-mini`; automatically escalate to `gpt-4o` when a service snippet contains multiple `"Service Credit"` tables or fails `uptime\_commitment\_percent == credit\_tiers\[0].uptime\_below\_percent` self-consistency.

\* \*\*Error Budget \& Burn Rate:\*\* `0.5%` monthly availability error budget with a 14.4x 1-hour fast-burn alert that locks traffic onto the validated fallback model.



\---



\## Edition-to-Edition Change Detection (Nov 17 vs. Dec 1, 2026)

Running `src/diff\_editions.py` across consecutive Microsoft Licensing releases flagged \*\*7 services\*\* with deltas (`results/changes.md`), including:

\* \*\*Confirmed SLA Addition:\*\* `Azure AI Gateway SLA and boundaries` transitioned from unrepresented (`None`) in the Nov 17 edition to a `99.95%` single-region commitment (`< 99.95% → 10%`, `< 99% → 25%`) in the Dec 1 edition—matching Microsoft's official \*Additions/Updates\* changelog.

\* \*\*LLM Drift Audit:\*\* Surfaced minor non-deterministic phrasing variations in `exclusions` lists (e.g., `Key Vault` capitalization) and tier-selection variance on multi-table services (`Azure Firewall`, `Storage Accounts`), demonstrating why deterministic diffing requires normalized string comparison and multi-table routing.



\---



\## Security, Privacy \& Honest Scope

\* \*\*Public Data Only:\*\* Built exclusively on publicly available Microsoft Licensing SLA documents (`https://aka.ms`). No internal Microsoft systems, customer data, or proprietary telemetry are used.

\* \*\*Prompt Injection \& Secret Hygiene:\*\* Document snippets are treated as untrusted text inside isolated user prompts with strict Pydantic schema enforcement; API keys are stored solely in gitignored `.env` files.

\* \*\*Honest Scope:\*\* Personal reliability engineering portfolio project scoped to 25 Azure services to validate evaluation methodology, SLI/SLO design, and cost-precision routing trade-offs.



\---



\## How to Run

```bash

git clone https://github.com/sadafakhan81

cd azure-sla-doc-intelligence

python -m venv .venv

.venv\\Scripts\\activate

pip install -r requirements.txt

copy .env.example .env  # Add your OPENAI\_API\_KEY



\# Parse, extract, evaluate, store, and serve

python -m src.parse data/raw/sla-2026-12-01.docx results/sla-2026-12-01.md

python -m src.extract --model gpt-4o-mini --text results/sla-2026-12-01.md --labels data/labels/labels.csv --out results/mini.json

python -m src.extract --model gpt-4o --text results/sla-2026-12-01.md --labels data/labels/labels.csv --out results/frontier.json

python -m src.evaluate --labels data/labels/labels.csv --pred results/mini.json --model gpt-4o-mini

python -m src.store

uvicorn src.main:app --reload

```




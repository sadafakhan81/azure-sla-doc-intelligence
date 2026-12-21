\# Reliability Engineering \& SLO Design — Azure SLA Document Intelligence



\## 1. Service Level Indicators (SLIs) \& Service Level Objectives (SLOs)



We define separate reliability targets for our default fast path (`gpt-4o-mini`) and high-accuracy fallback path (`gpt-4o`) based on empirical evaluation across 25 Azure services (175 total numeric fields).



| SLI | Definition | Default Path (`gpt-4o-mini`) SLO | Frontier Fallback (`gpt-4o`) SLO | Alert Trigger |

| :--- | :--- | :--- | :--- | :--- |

| \*\*Pipeline Availability\*\* | % of extraction requests returning valid HTTP 200 + parsed Pydantic JSON | `>= 99.5%` | `>= 99.9%` | Burn rate > 2x over 1h |

| \*\*Tail Latency (p95)\*\* | 95th percentile end-to-end extraction latency per service section | `<= 4.0s` (measured: `3.46s`) | `<= 3.0s` (measured: `2.01s`) | p95 > SLO for 15 min |

| \*\*Critical Field Precision\*\* | Exact numeric match on `uptime\_commitment\_percent` \& `credit\_tier\_1\_below` | `>= 85.0%` (escalate if lower) | `>= 95.0%` (measured: `96.4%` overall) | Precision < 94% on canary eval |

| \*\*Schema Validity\*\* | % of responses strictly conforming to `SlaCommitment` Pydantic schema | `100.0%` | `100.0%` | Any schema validation failure |

| \*\*Correct Abstention Rate\*\* | % of absent fields (`null` in ground truth) where model returns `null` | `>= 98.0%` (measured: `100%`, `38/38`) | `>= 99.0%` (measured: `100%`, `38/38`) | Any hallucinated non-null value |

| \*\*Unit Cost Efficiency\*\* | API cost per correctly extracted field | `<= $0.00005` (`$0.000042`) | `<= $0.00075` (`$0.000670`) | > 20% token surge per doc |



\---



\## 2. External SLA vs. Internal SLO Margin

\* \*\*Internal Composite Pipeline SLO:\*\* `96.0%` field precision and `99.5%` availability.

\* \*\*External Consumer SLA Commitment:\*\* `92.0%` field precision and `99.0%` availability.

\* \*\*Engineering Margin:\*\* A \*\*4.0% precision buffer\*\* and \*\*0.5% availability buffer\*\* absorb upstream OpenAI API transient rate limits (HTTP 429) and structural formatting changes in monthly Microsoft SLA editions before breaching user commitments.



\---



\## 3. Error Budget \& Burn-Rate Alert Policy

\* \*\*Monthly Error Budget:\*\* At a `99.5%` availability SLO over 1,000 monthly service extractions, the error budget is \*\*5 failed extractions/month\*\* (or \*\*0.5% budget\*\*).

\* \*\*Fast-Burn Alert (Page / Immediate Action):\*\* If \*\*2% of the monthly error budget\*\* is consumed within \*\*1 hour\*\* (14.4x burn rate), automated routing shifts 100% of traffic to the fallback model and freezes prompt/schema deployments.

\* \*\*Slow-Burn Alert (Ticket / Investigation):\*\* If \*\*5% of the monthly error budget\*\* is consumed over \*\*6 hours\*\*, log failing service sections for prompt refinement.

\* \*\*Budget Exhausted Policy:\*\* When remaining error budget hits `0%`, all non-critical batch runs pause and production traffic locks onto the validated `gpt-4o` configuration until postmortem remediation completes.



\---



\## 4. Confidence-Based Model Routing Architecture

Evaluation proved that `gpt-4o-mini` achieves \*\*100% precision on Tier 2/3 credits and 100% abstention (`38/38`)\*\* at \*\*1/16th the cost\*\* of `gpt-4o`, but drops to \*\*64.0% precision\*\* on `uptime\_commitment\_percent` when a service section contains multiple configuration tables.



\*\*Routing Policy:\*\*

1\. \*\*Default Route (`gpt-4o-mini`):\*\* Process all incoming service sections via `gpt-4o-mini` (`$0.00021/doc`).

2\. \*\*Automatic Escalation to `gpt-4o` (`$0.00354/doc`):\*\* Route to `gpt-4o` if any of three triggers fire:

&#x20;  \* Pydantic schema validation fails or `uptime\_commitment\_percent` is `null` despite non-empty `credit\_tiers`.

&#x20;  \* Extracted `uptime\_commitment\_percent` does not match `credit\_tiers\[0].uptime\_below\_percent` (self-consistency check).

&#x20;  \* Service snippet contains multiple `"Service Credit"` tables (multi-tier/multi-zone ambiguity, detected in \~32% of Azure services).

3\. \*\*Projected Impact:\*\* Routing \~68% of single-table services to `gpt-4o-mini` and escalating \~32% multi-table services to `gpt-4o` holds composite precision above \*\*95%\*\* while cutting cost per correct field by \*\*\~65%\*\* compared to running `gpt-4o` on every document.



\---



\## 5. Canary Deployment \& Rollback Rules

\* \*\*Canary Rollout:\*\* Any change to `PROMPT`, `SlaCommitment` schema, or model version serves \*\*10% of extraction traffic\*\* (or a 10-service shadow slice) first.

\* \*\*Promotion Gate:\*\* Promote to 100% only if schema validity = `100%`, abstention rate >= `98%`, and critical-field precision shows zero regression against the 25-service golden set (`data/labels/labels.csv`).

\* \*\*Rollback Trigger:\*\* Immediate automated rollback to the previous Git commit tag if schema validation drops below `100%` or p95 latency exceeds `4.0s` over 20 consecutive requests.



\---



\## 6. Edition-to-Edition Change Detection Method

1\. Parse both the previous edition (`sla-2026-11-17.docx`) and current edition (`sla-2026-12-01.docx`) using Docling.

2\. Run the same extractor pipeline across both Markdown outputs.

3\. Diff extracted JSON objects field-by-field (`uptime\_commitment\_percent`, `credit\_tiers`, `exclusions`) and write human-auditable diffs to `results/changes.md`.




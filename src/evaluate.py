import argparse, csv, json, math

FIELDS = [
    "uptime_commitment_percent",
    "credit_tier_1_below",
    "credit_tier_1_percent",
    "credit_tier_2_below",
    "credit_tier_2_percent",
    "credit_tier_3_below",
    "credit_tier_3_percent",
]

# OpenAI standard API pricing per 1M tokens (USD)
PRICING = {
    "gpt-4o-mini": {"in": 0.15, "out": 0.60},
    "gpt-4o":      {"in": 2.50, "out": 10.00},
}

def get_pred_value(ext: dict, field: str):
    if field == "uptime_commitment_percent":
        return ext.get("uptime_commitment_percent")
    tiers = ext.get("credit_tiers") or []
    idx = int(field.split("_")[2]) - 1
    if idx >= len(tiers):
        return None
    key = "uptime_below_percent" if field.endswith("_below") else "credit_percent"
    return tiers[idx].get(key)

def percentile(values: list[float], p: float) -> float:
    s = sorted(values)
    k = (len(s) - 1) * (p / 100.0)
    f, c = math.floor(k), math.ceil(k)
    if f == c:
        return s[int(k)]
    return s[f] * (c - k) + s[c] * (k - f)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--model", required=True)
    args = ap.parse_args()

    with open(args.labels, encoding="utf-8") as f:
        labels = {r["service_name"]: r for r in csv.DictReader(f)}
    with open(args.pred, encoding="utf-8") as f:
        preds = {r["service"]: r for r in json.load(f)}

    print(f"=== Evaluation: {args.model} ({len(labels)} services) ===")
    total_tp = total_fp = total_fn = total_abstain_ok = total_abstain = 0

    for field in FIELDS:
        tp = fp = fn = abstain_ok = abstain_total = 0
        for svc, lab in labels.items():
            truth = lab[field].strip()
            ext = preds.get(svc, {}).get("extraction", {})
            got = get_pred_value(ext, field)
            if truth == "":
                abstain_total += 1
                if got is None:
                    abstain_ok += 1
                else:
                    fp += 1
            elif got is None:
                fn += 1
            elif abs(float(got) - float(truth)) < 0.001:
                tp += 1
            else:
                fp += 1
                fn += 1

        total_tp += tp
        total_fp += fp
        total_fn += fn
        total_abstain_ok += abstain_ok
        total_abstain += abstain_total

        prec = tp / (tp + fp) if (tp + fp) else 1.0
        rec = tp / (tp + fn) if (tp + fn) else 1.0
        print(f"{field:28s} | P={prec:.3f} | R={rec:.3f} | Abstain={abstain_ok}/{abstain_total}")

    overall_p = total_tp / (total_tp + total_fp) if (total_tp + total_fp) else 0
    overall_r = total_tp / (total_tp + total_fn) if (total_tp + total_fn) else 0
    print("-" * 70)
    print(f"OVERALL NUMERIC FIELDS       | P={overall_p:.3f} | R={overall_r:.3f} | Abstain={total_abstain_ok}/{total_abstain}")

    secs = [r["seconds"] for r in preds.values()]
    in_tok = sum(r["input_tokens"] for r in preds.values())
    out_tok = sum(r["output_tokens"] for r in preds.values())
    rates = PRICING.get(args.model, {"in": 0.0, "out": 0.0})
    cost = (in_tok / 1_000_000) * rates["in"] + (out_tok / 1_000_000) * rates["out"]
    cost_per_correct = cost / total_tp if total_tp else 0

    print(f"Latency: p50={percentile(secs, 50):.2f}s | p95={percentile(secs, 95):.2f}s | max={max(secs):.2f}s")
    print(f"Tokens:  input={in_tok:,} | output={out_tok:,}")
    print(f"Cost:    total=${cost:.5f} | per_doc=${cost/len(preds):.5f} | per_correct_field=${cost_per_correct:.6f}")
    print()

if __name__ == "__main__":
    main()

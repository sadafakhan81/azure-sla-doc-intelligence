import argparse, csv, json, os, time
from dotenv import load_dotenv
from openai import OpenAI
from src.schema import SlaCommitment

load_dotenv()
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

PROMPT = """Extract the SLA commitment ONLY for the named Azure service from the text.
Rules:
- Stop reading if another service section begins. Never pull numbers from adjacent services.
- Return null for any field not stated in the snippet. Never guess.
- Return percentages as plain numbers (e.g., 99.95, not '99.95%').
- If uptime_commitment_percent is not stated separately in prose, set it equal to the highest uptime_below_percent threshold in the Service Credit table (e.g., if Tier 1 is '< 99.9%', uptime_commitment_percent is 99.9).
- Return dates in ISO format (YYYY-MM-DD)."""

def get_service_snippet(text: str, service: str) -> str:
    heading = f"#### {service}".lower()
    start = text.lower().find(heading)
    if start < 0:
        start = text.lower().rfind(service.lower())
    if start < 0:
        return text[:6000]
    next_heading = text.find("\n#### ", start + len(heading))
    end = next_heading if next_heading > start else min(len(text), start + 6000)
    return text[start:end]

def extract(service: str, text: str, model: str):
    start = time.time()
    resp = client.responses.parse(
        model=model,
        input=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Service: {service}\n\n{text}"}
        ],
        text_format=SlaCommitment
    )
    return resp.output_parsed, time.time() - start, resp.usage

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.text, encoding="utf-8") as f:
        text = f.read()
    with open(args.labels, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    results = []
    for row in rows:
        svc = row["service_name"]
        snippet = get_service_snippet(text, svc)

        out, secs, usage = extract(svc, snippet, args.model)
        results.append({
            "service": svc,
            "seconds": round(secs, 2),
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "extraction": out.model_dump()
        })
        print(f"{svc}: done in {round(secs, 1)}s")

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("Saved results to", args.out)

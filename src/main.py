import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.extract import extract

app = FastAPI(
    title="Azure SLA Document Intelligence API",
    description="Extracts structured Azure SLA commitments with SLI/SLO-driven model routing.",
)

class ExtractRequest(BaseModel):
    service_name: str
    sla_text: str

@app.get("/health")
def health():
    return {"status": "ok", "default_model": "gpt-4o-mini", "fallback_model": "gpt-4o"}

@app.get("/services")
def list_services():
    with open("results/frontier.json", encoding="utf-8") as f:
        return json.load(f)

@app.get("/services/{service_name}")
def get_service(service_name: str):
    with open("results/frontier.json", encoding="utf-8") as f:
        data = json.load(f)
    for item in data:
        if item["service"].lower() == service_name.lower():
            return item
    raise HTTPException(status_code=404, detail="Service not found")

@app.post("/extract")
def extract_with_routing(req: ExtractRequest):
    # Route multi-table sections directly to frontier model; otherwise try mini first
    multi_table = req.sla_text.lower().count("service credit") > 1
    if multi_table:
        out, secs, usage = extract(req.service_name, req.sla_text, "gpt-4o")
        return {"routed_to": "gpt-4o", "reason": "multi_table_detected", "seconds": round(secs, 2), "extraction": out.model_dump()}

    out, secs, usage = extract(req.service_name, req.sla_text, "gpt-4o-mini")
    tiers = out.credit_tiers or []
    inconsistent = out.uptime_commitment_percent is None or (
        len(tiers) > 0 and abs(out.uptime_commitment_percent - tiers[0].uptime_below_percent) > 0.001
    )
    if inconsistent:
        out, secs2, usage2 = extract(req.service_name, req.sla_text, "gpt-4o")
        return {"routed_to": "gpt-4o", "reason": "mini_self_consistency_fallback", "seconds": round(secs + secs2, 2), "extraction": out.model_dump()}

    return {"routed_to": "gpt-4o-mini", "reason": "single_table_high_confidence", "seconds": round(secs, 2), "extraction": out.model_dump()}

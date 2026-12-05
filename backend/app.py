from __future__ import annotations
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ["auth-api", "payments-api", "search", "notifications", "reports", "media-resize", "web-gateway", "ledger"]
RAW = json.loads((ROOT / "service-usage.json").read_text(encoding="utf-8"))

def prepare(rows):
    seen, unique = set(), []
    for row in rows:
        key = json.dumps(row, sort_keys=True, separators=(",", ":"))
        if key not in seen:
            seen.add(key); unique.append(row)
    return unique, len(rows) - len(unique)

RECORDS, DUPLICATES = prepare(RAW)
app = FastAPI(title="Service Operations Dashboard")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

def filtered(service=None, start_date=None, end_date=None, region=None):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(400, "start_date must be on or before end_date")
    return [r for r in RECORDS if r["service"] in SERVICES and (not service or r["service"] == service) and (not start_date or r["date"] >= start_date) and (not end_date or r["date"] <= end_date) and (not region or r["region"] == region)]

def summary(rows):
    req=sum(r["requests"] for r in rows); err=sum(r["errors"] for r in rows)
    costs=[r["cost_usd"] for r in rows if r["cost_usd"] >= 0]
    lat=[r["p95_ms"] for r in rows if r["p95_ms"] is not None]
    return {"total_requests":req,"total_errors":err,"error_rate":err/req*100 if req else 0,"total_cost_usd":round(sum(costs),2),"average_daily_p95_ms":round(sum(lat)/len(lat),1) if lat else None,"record_count":len(rows)}

@app.get("/api/health")
def health(): return {"status":"ok"}
@app.get("/api/services")
def services(): return SERVICES
@app.get("/api/usage")
def usage(service: Optional[str]=None,start_date: Optional[date]=None,end_date: Optional[date]=None,region: Optional[str]=None):
    if service and service not in SERVICES: raise HTTPException(400,"Unknown service")
    return filtered(service,str(start_date) if start_date else None,str(end_date) if end_date else None,region)
@app.get("/api/summary")
def summary_endpoint(service: Optional[str]=None,start_date: Optional[date]=None,end_date: Optional[date]=None,region: Optional[str]=None):
    if service and service not in SERVICES: raise HTTPException(400,"Unknown service")
    rows=filtered(service,str(start_date) if start_date else None,str(end_date) if end_date else None,region)
    s=summary(rows); s.update(service_count=len({r['service'] for r in rows})); return s
@app.get("/api/data-quality")
def quality():
    expected_dates={ (date(2026,10,1)+timedelta(days=i)).isoformat() for i in range(30) }
    pairs={(r['date'],r['service']) for r in RECORDS if r['service'] in SERVICES}
    missing=[{"date":d,"service":s} for d in sorted(expected_dates) for s in SERVICES if (d,s) not in pairs]
    unresolved=[r for r in RECORDS if r['service'] not in SERVICES]
    return {"raw_record_count":len(RAW),"exact_duplicate_count":DUPLICATES,"valid_analytical_record_count":sum(r['service'] in SERVICES for r in RECORDS),"missing_latency_count":sum(r['p95_ms'] is None for r in RAW),"invalid_cost_count":sum(r['cost_usd']<0 for r in RAW),"unresolved_service_identity_count":len(unresolved),"missing_service_days":missing,"missing_service_day_count":len(missing),"excluded_record_count":DUPLICATES+len(unresolved),"unassigned_records":unresolved,"decisions":["Exact duplicate copies omitted from aggregates.","Missing latency is excluded only from latency averages.","Negative cost is excluded only from cost totals.","Unresolved service identities are omitted from known-service aggregates."]}
@app.get("/api/services/{service_name}/stats")
def service_stats(service_name: str,start_date: Optional[date]=None,end_date: Optional[date]=None):
    if service_name not in SERVICES: raise HTTPException(404,"Unknown service")
    rows=filtered(service_name,str(start_date) if start_date else None,str(end_date) if end_date else None)
    return {**summary(rows),"service":service_name,"daily_usage":rows}

@app.get("/api/alerts")
def alerts(service: Optional[str]=None):
    targets = [service] if service in SERVICES else SERVICES
    output=[]
    for name in targets:
        rows=sorted([r for r in RECORDS if r['service']==name and r['p95_ms'] is not None],key=lambda r:r['date'])
        if len(rows)<6: continue
        midpoint=len(rows)//2
        before=rows[:midpoint]; after=rows[midpoint:]
        a=sum(r['p95_ms'] for r in before)/len(before); b=sum(r['p95_ms'] for r in after)/len(after)
        if a and b/a >= 1.5:
            output.append({"service":name,"before_average_ms":round(a,1),"after_average_ms":round(b,1),"change_percent":round((b/a-1)*100,1),"window_start":before[0]['date'],"window_end":after[-1]['date']})
    return output


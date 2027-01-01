from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from database import engine
from models import Technique, Tactic
from typing import Literal

app = FastAPI()
AssetType = Literal["PLC", "HMI", "EWS", "NET", "FW", "ITOT", "SAFE", "HIST", "GEN"]

@app.get("/")
def read_root():
    return {"message": "OT Security Platform API  is running"}

@app.get("/techniques")
def list_techniques(asset: AssetType | None = None, tactic: str | None = None):
    with Session(engine) as session:
        query = session.query(Technique).order_by(Technique.id)
        if asset:
            query = query.filter(Technique.asset == asset)
        if tactic:
            if session.get(Tactic, tactic) is None:
                raise HTTPException(status_code=422, detail=f"unknown tactic '{tactic}'")
            query = query.filter(Technique.tactics.any(Tactic.id == tactic))
        techniques = query.all()
        return [
            {
                "id": t.id,
                "name": t.name,
                "priority": t.priority,
                "asset": t.asset,
                "description": t.description,
                "tactics": [tactic.name for tactic in t.tactics],
            }
            for t in techniques
        ]

@app.get("/techniques/{technique_id}")
def get_technique(technique_id: str):
    with Session(engine) as session:
        t = session.get(Technique, technique_id)
        if t is None:
            raise HTTPException(status_code=404, detail="Technique not found")
        return {
            "id": t.id,
            "name": t.name,
            "priority": t.priority,
            "asset": t.asset,
            "description": t.description,
            "tactics": [tactic.name for tactic in t.tactics],
        }

@app.get("/tactics")
def list_tactics():
    with Session(engine) as session:
        tactics = session.query(Tactic).order_by(Tactic.sort_order).all()
        return [{"id": t.id, "name": t.name, "sort_order": t.sort_order} for t in tactics]
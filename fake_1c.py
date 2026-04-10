from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()

class Item(BaseModel):
    name: str
    qty: float
    price: float
    total: float

class Invoice(BaseModel):
    number: str
    date: str
    supplier: str
    items: List[Item]
    total_sum: float

@app.get("/")
def root():
    return {"status": "fake 1c running"}

@app.post("/api/invoice")
def create_invoice(invoice: Invoice):
    print("📥", invoice)
    return {"status": "ok", "id": 123}

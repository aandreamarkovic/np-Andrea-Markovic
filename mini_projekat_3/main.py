from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Rezervacije API", version="1.0.0")

TARIFE: dict[str, float] = {
    "standardna": 1.0,
    "sezonska": 1.3,
    "promotivna": 0.8,
}


class ZahtjevCijene(BaseModel):
    noci: int = Field(ge=1, le=30)
    cijena_noci: float = Field(gt=0, le=10_000)
    popust: float = Field(default=0.0, ge=0.0, le=1.0)
    tarifa: str = Field(default="standardna", max_length=20)


class OdgovorCijene(BaseModel):
    iznos: float
    tarifa: str


class OdgovorTarife(BaseModel):
    tarife: dict[str, float]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tarife", response_model=OdgovorTarife)
def tarife() -> OdgovorTarife:
    return OdgovorTarife(tarife=TARIFE)


@app.post("/cijena", response_model=OdgovorCijene)
def izracunaj(z: ZahtjevCijene) -> OdgovorCijene:
    kljuc = z.tarifa.strip().lower()
    if kljuc not in TARIFE:
        raise HTTPException(status_code=400, detail=f"Nepoznata tarifa: {z.tarifa}")
    iznos = z.noci * z.cijena_noci * TARIFE[kljuc] * (1 - z.popust)
    return OdgovorCijene(iznos=round(iznos, 2), tarifa=kljuc)

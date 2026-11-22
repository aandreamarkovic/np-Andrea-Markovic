import pytest
from fastapi.testclient import TestClient

from main import app

klijent = TestClient(app)


@pytest.fixture
def standardni_zahtjev() -> dict:
    return {"noci": 3, "cijena_noci": 80.0}


def test_health_vraca_ok():
    odgovor = klijent.get("/health")
    assert odgovor.status_code == 200
    assert odgovor.json() == {"status": "ok"}


def test_tarife_vraca_tri_tarife():
    odgovor = klijent.get("/tarife")
    assert odgovor.status_code == 200
    assert set(odgovor.json()["tarife"]) == {"standardna", "sezonska", "promotivna"}


def test_cijena_bez_popusta(standardni_zahtjev):
    odgovor = klijent.post("/cijena", json=standardni_zahtjev)
    assert odgovor.status_code == 200
    assert odgovor.json() == {"iznos": 240.0, "tarifa": "standardna"}


@pytest.mark.parametrize(
    "noci, cijena_noci, popust, tarifa, ocekivano",
    [
        (1, 100.0, 0.0, "standardna", 100.0),
        (2, 50.0, 0.5, "standardna", 50.0),
        (3, 80.0, 1.0, "standardna", 0.0),
        (3, 100.0, 0.0, "sezonska", 390.0),
        (3, 100.0, 0.0, "promotivna", 240.0),
        (30, 10_000.0, 0.0, "sezonska", 390_000.0),
    ],
)
def test_cijena_parametrizovano(noci, cijena_noci, popust, tarifa, ocekivano):
    odgovor = klijent.post(
        "/cijena",
        json={
            "noci": noci,
            "cijena_noci": cijena_noci,
            "popust": popust,
            "tarifa": tarifa,
        },
    )
    assert odgovor.status_code == 200
    assert odgovor.json()["iznos"] == pytest.approx(ocekivano)


def test_tarifa_ne_gleda_velika_slova_i_razmake(standardni_zahtjev):
    odgovor = klijent.post(
        "/cijena", json={**standardni_zahtjev, "tarifa": "  Sezonska "}
    )
    assert odgovor.status_code == 200
    assert odgovor.json()["tarifa"] == "sezonska"


@pytest.mark.parametrize(
    "neispravan",
    [
        {"noci": 0, "cijena_noci": 80.0},
        {"noci": 31, "cijena_noci": 80.0},
        {"noci": 3, "cijena_noci": 0.0},
        {"noci": 3, "cijena_noci": -5.0},
        {"noci": 3, "cijena_noci": 80.0, "popust": 1.5},
        {"noci": 3, "cijena_noci": 80.0, "popust": -0.1},
        {"noci": "tri", "cijena_noci": 80.0},
        {"cijena_noci": 80.0},
    ],
)
def test_neispravan_unos_vraca_422(neispravan):
    odgovor = klijent.post("/cijena", json=neispravan)
    assert odgovor.status_code == 422


def test_nepoznata_tarifa_vraca_400(standardni_zahtjev):
    odgovor = klijent.post("/cijena", json={**standardni_zahtjev, "tarifa": "vip"})
    assert odgovor.status_code == 400
    assert "Nepoznata tarifa" in odgovor.json()["detail"]


def test_predugacak_naziv_tarife_vraca_422(standardni_zahtjev):
    odgovor = klijent.post("/cijena", json={**standardni_zahtjev, "tarifa": "x" * 50})
    assert odgovor.status_code == 422


def test_nepostojeci_endpoint_vraca_404():
    assert klijent.get("/nepostoji").status_code == 404

from citaci import CsvCitac, ListaCitac
from izvjestaji import ProbniIzvjestaj
from obracun import Obracun
from rezervacija import Rezervacija


def test_iznos_rezervacije():
    r = Rezervacija("Jovana", 4, 50.0)
    assert r.iznos == 200.0


def test_obracun_racuna_iznose():
    citac = ListaCitac([Rezervacija("Jovana", 4, 50.0), Rezervacija("Luka", 2, 90.0)])
    obracun = Obracun(citac, ProbniIzvjestaj())
    assert obracun.izracunaj() == [200.0, 180.0]


def test_obracun_objavljuje_izvjestaj():
    izvjestaj = ProbniIzvjestaj()
    obracun = Obracun(ListaCitac([Rezervacija("Milica", 3, 70.0)]), izvjestaj)
    obracun.pokreni()
    assert izvjestaj.objavljeno == [210.0]


def test_prazna_lista():
    obracun = Obracun(ListaCitac([]), ProbniIzvjestaj())
    assert obracun.pokreni() == []


def test_csv_citac(tmp_path):
    p = tmp_path / "r.csv"
    p.write_text("gost,noci,cijena_noci\nJovana,4,50\nLuka,2,90\n", encoding="utf-8")
    assert CsvCitac(p).procitaj() == [
        Rezervacija("Jovana", 4, 50.0),
        Rezervacija("Luka", 2, 90.0),
    ]

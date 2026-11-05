import csv
from pathlib import Path

from rezervacija import Rezervacija


class CsvCitac:
    def __init__(self, putanja: Path) -> None:
        self.putanja = putanja

    def procitaj(self) -> list[Rezervacija]:
        rezervacije = []
        with self.putanja.open(newline="", encoding="utf-8") as f:
            for red in csv.DictReader(f):
                gost = red["gost"]
                noci = int(red["noci"])
                cijena = float(red["cijena_noci"])
                rezervacije.append(Rezervacija(gost, noci, cijena))
        return rezervacije


class ListaCitac:
    def __init__(self, rezervacije: list[Rezervacija]) -> None:
        self.rezervacije = rezervacije

    def procitaj(self) -> list[Rezervacija]:
        return self.rezervacije

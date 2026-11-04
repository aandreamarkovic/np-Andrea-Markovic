import csv
from pathlib import Path


def prosjecna_cijena(putanja: Path) -> float:
    ukupno, noci = 0.0, 0
    with putanja.open(newline="", encoding="utf-8") as f:
        for red in csv.DictReader(f):
            n = int(red["noci"])
            ukupno += n * float(red["cijena_noci"])
            noci += n
    if noci == 0:
        raise ValueError("Nema ostvarenih noćenja")
    return ukupno / noci

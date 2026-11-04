# Napredno programiranje – Andrea Marković

Repozitorijum za mini projekte i završni projekat iz predmeta Napredno programiranje.

## Okruženje

- Python 3.14, VS Code
- ruff (linter i formater), pytest (testovi)

## Zadatak 1: prosjecna_cijena

Funkcija `prosjecna_cijena(putanja)` u `cijene.py` vraća prosječnu cijenu noćenja
ponderisanu brojem noćenja iz CSV datoteke (kolone: gost, noci, cijena_noci).
Test je u `test_cijene.py`.

## Pokretanje

```
pytest -q
ruff check . && ruff format .
```

## Upotrijebljeni prompt

```
Kontekst: Python 3.12; podaci o rezervacijama u CSV datoteci (kolone: gost, noci, cijena_noci).
Zadatak: napisati funkciju koja vraća prosječnu cijenu noćenja ponderisanu brojem noćenja.
Ograničenja: samo standardna biblioteka, type hints, obrada grešaka (prazna datoteka, neispravni podaci).
Format odgovora: kod, tri pytest testa i kratko obrazloženje rješenja.
```


## Uočeni nedostaci generisanog koda

- Kad sam pokrenula funkciju sa fajlom koji ne postoji, program je pukao sa FileNotFoundError. Funkcija ne provjerava da li fajl postoji.
- Probala sam da u CSV upišem "tri" umjesto 3 za broj noći i dobila sam ValueError iz int(). Greška je nejasna, ne vidi se koji red je problem.
- Ako u CSV-u nema kolone noci, puca sa KeyError.
- Test provjerava samo kad je sve u redu. Nema testa za prazan fajl, iako funkcija za to ima raise ValueError.
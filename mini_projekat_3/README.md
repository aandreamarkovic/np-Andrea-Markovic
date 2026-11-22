# Mini projekat 3 – testiran i obezbijeđen API

API za obračun cijene rezervacije iz nedjelje 5, proširen tarifama iz ranijih projekata.
Napisan je u FastAPI-ju, testiran sa pytest-om, a GitHub Actions pri svakom push-u pokreće
ruff, mypy, pytest, bandit i pip-audit.

## Endpointi

- `GET /health` – provjera da li servis radi, vraća `{"status": "ok"}`
- `GET /tarife` – vraća dostupne tarife i njihove množioce
- `POST /cijena` – prima `noci`, `cijena_noci`, opciono `popust` i `tarifa`, vraća iznos

Pydantic model `ZahtjevCijene` ograničava ulaz: noći 1–30, cijena veća od 0 i do 10 000,
popust 0–1, naziv tarife do 20 znakova. Sve van toga vraća 422 prije nego što dođe do
moje funkcije. Nepoznata tarifa vraća 400 sa porukom.

## Pokretanje

```
pip install -r requirements.txt
python -m uvicorn main:app --reload      # dokumentacija: http://127.0.0.1:8000/docs
python -m pytest -q
python -m ruff check . && python -m ruff format .
python -m bandit -r main.py
python -m pip_audit -r requirements.txt
```

## Testovi (21)

- `/health` i `/tarife` vraćaju 200 i očekivani sadržaj
- obračun bez popusta, parametrizovano sa popustom 0.5 i 1.0, sa sezonskom i promotivnom
  tarifom, i na gornjim granicama (30 noći, cijena 10 000)
- naziv tarife sa razmacima i velikim slovima se prihvata
- 8 neispravnih unosa vraća 422: noći 0 i 31, cijena 0 i negativna, popust 1.5 i -0.1,
  tekst umjesto broja, nedostaje obavezno polje
- nepoznata tarifa vraća 400, predug naziv 422, nepostojeća putanja 404

## CI

Workflow `.github/workflows/ci.yml` radi u folderu `mini_projekat_3` na Ubuntu sa Pythonom
3.12 i redom pokreće: ruff check, ruff format --check, mypy, pytest, bandit, pip-audit.
Ako bilo koji korak padne, commit je označen crveno.

## Bezbjednosni pregled

**bandit** – `No issues identified` (31 linija koda).

**pip-audit** – kad sam pokrenula `pip_audit` bez `-r`, skenirao je sve pakete na računaru
i našao 133 ranjivosti u 9 paketa. Od toga:

- `starlette`, `anyio`, `certifi`, `urllib3`, `python-multipart` su zavisnosti ovog projekta
  (FastAPI i httpx ih vuku). Nadogradila sam ih na verzije iz kolone "Fix Versions" i u
  `requirements.txt` zaključala minimalne sigurne verzije, da i CI i svako ko klonira repo
  dobije ispravljene.
- `pillow`, `gitpython`, `dnspython`, `pip` nijesu zavisnosti projekta, nego drugi paketi na
  mom računaru. Nijesu u `requirements.txt` pa ne utiču na API.

Poslije nadogradnje `pip_audit -r requirements.txt` vraća `No known vulnerabilities found`.

## Rizici i mjere

1. **Neispravan ili zlonamjeran unos** – neko pošalje negativnu cijenu, 10 000 noći ili
   tekst umjesto broja. Mjera: Pydantic `Field` ograničenja na svakom polju, pa API vraća
   422 prije nego što se išta izračuna. Pokriveno sa 8 testova.
2. **Ranjive zavisnosti** – paketi koje ne pišem ja, ali ih moj API koristi, mogu imati
   poznate propuste (pip-audit ih je i našao). Mjera: pip-audit u CI-u na svakom push-u i
   minimalne verzije u `requirements.txt`.
3. **Tajne u kodu** – API ključevi ili lozinke upisani u fajl završe na GitHubu. Mjera: u ovom
   projektu nema tajni, a bandit u CI-u bi prijavio hardkodiranu lozinku. Kad budu trebale,
   idu u varijable okruženja (`os.environ`), ne u kod.
4. **Nepouzdan izlaz u produkciji** – bez autentikacije svako može pozvati `/cijena`. Mjera:
   za ovaj zadatak nije tražena, ali prije produkcije bi se dodala autentikacija na svaki
   endpoint i ograničenje broja zahtjeva.

## Prompt koji sam koristila

```text
Napiši pytest testove za priloženi FastAPI servis. Pokrij:
1. uobičajene ulaze,
2. granične slučajeve (najmanja i najveća dozvoljena vrijednost svakog polja),
3. neispravne ulaze koji treba da vrate 422.
Koristi TestClient, ne pokreći server. Za svaki test napiši šta potvrđuje.
```

## Šta sam mijenjala u odnosu na prijedlog AI-ja

- AI je predložio testove za `noci` 1 i 30, ali ne i za 0 i 31 (vrijednosti odmah van
  granice). Dodala sam ih, jer su to tipična mjesta za grešku `>` / `>=`.
- Predložio je `assert iznos == 240.0` i za float rezultate sa popustom; za te sam koristila
  `pytest.approx`.
- Za nepoznatu tarifu je predložio da vraća 422, ali 422 je rezervisan za Pydantic validaciju
  oblika podataka. Nepoznata tarifa je logička greška pa vraća 400 sa porukom.
- Predložio je workflow koji pokreće testove iz korijena repoa, ali tamo su i MP1 i MP2, pa
  sam dodala `working-directory: mini_projekat_3`.
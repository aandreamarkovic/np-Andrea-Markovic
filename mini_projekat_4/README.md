# Mini projekat 4 – optimizacija i skaliranje

Za sporu funkciju sam uzela obračun iznosa rezervacija iz mini projekta 3 (ista formula kao u endpointu `/cijena`: `noci * cijena_noci * faktor_tarife * (1 - popust)`), samo primijenjen na milion rezervacija u običnoj Python petlji, pa zbir po tarifi. To mi je bilo prirodno jer sam taj kod već imala i razumijem ga.

Koraci: profilisanje → ubrzanje NumPy-jem uz isti rezultat → skaliranje na 4 miliona redova pomoću Dask-a.

## Fajlovi

| Fajl | Šta radi |
|---|---|
| `obracun.py` | `obracun_sporo` / `ukupno_po_tarifi_sporo` (petlja) i `obracun_brzo` / `ukupno_po_tarifi_brzo` (NumPy) |
| `podaci.py` | pravi nasumične rezervacije (fiksan seed) kao NumPy nizove, kao listu dict-ova i kao Parquet fajlove |
| `profilisanje.py` | korak 1: `timeit` + `cProfile` spore verzije → `rezultati/profil.txt` |
| `mjerenje.py` | korak 2: petlja vs NumPy za 10k / 100k / 1M redova, provjera rezultata → `rezultati/ubrzanje.csv` i `.png` |
| `dask_skaliranje.py` | korak 3: pandas vs Dask (1, 2, 4 radnika) nad svim Parquet fajlovima, Amdahl → `rezultati/dask.csv`, `.png`, `amdahl.txt` |
| `test_obracun.py` | 7 pytest testova (spora i brza verzija daju isto, granice, greške) |

## 1. Profilisanje

```
python profilisanje.py
```

```
ukupno_po_tarifi_sporo za 1,000,000 rezervacija: 0.465 s po pozivu
         5000008 function calls in 1.757 seconds

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.423    0.423    1.757    1.757 obracun.py:29(ukupno_po_tarifi_sporo)
        1    0.705    0.705    1.102    1.102 obracun.py:14(obracun_sporo)
  2000000    0.254    0.000    0.254    0.000 {method 'lower' of 'str' objects}
  2000000    0.231    0.000    0.231    0.000 {method 'strip' of 'str' objects}
  1000000    0.144    0.000    0.144    0.000 {method 'append' of 'list' objects}
```

Usko grlo je sama Python petlja u `obracun_sporo` (0.705 s sopstvenog vremena), a na to dolazi još 4 miliona poziva `strip()` i `lower()` jer se tarifa čisti za svaki red posebno, dvaput (jednom u obračunu, jednom u zbiru). Petlja nad nizom brojeva je po slajdu signal da postoji vektorska operacija – zato sam išla na NumPy.

(cProfile usporava kod, zato je 1.757 s u profileru, a 0.465 s u `timeit`-u.)

## 2. Ubrzanje – NumPy

Umjesto liste dict-ova podaci su četiri niza (`noci`, `cijena_noci`, `popust`, `tarifa_id`). Formula se primijeni na cijeli niz odjednom, tarifa je indeks u niz faktora (`faktori[tarifa_id]`), a zbir po tarifi radi `np.bincount(tarifa_id, weights=iznosi)` bez petlje.

```
python mjerenje.py
```

| redova | Python petlja (s) | NumPy (s) | ubrzanje |
|---:|---:|---:|---:|
| 10 000 | 0.0045 | 0.0001 | 78.4× |
| 100 000 | 0.0416 | 0.0013 | 31.9× |
| 1 000 000 | 0.4379 | 0.0205 | 21.4× |

![ubrzanje](rezultati/ubrzanje.png)

Traženo je najmanje 5×, dobila sam 21× na milion redova. Ubrzanje je manje na velikom skupu jer NumPy mora da prođe kroz više memorije, a petlja je ionako spora linearno.

**Isti rezultat:** `mjerenje.py` poredi iznose spore i brze verzije sa `np.allclose(rtol=1e-9)` i zbirove po tarifi na cent – ako se razlikuju, skripta pada. Isto provjeravaju i testovi.

## 3. Skaliranje – Dask

`podaci.py` napravi 8 Parquet fajlova × 500 000 redova (4 miliona rezervacija). `dask_skaliranje.py` radi isti obračun pa prosjek i zbir po tarifi:

```
python podaci.py
python dask_skaliranje.py
```

| verzija | vrijeme (s) | u odnosu na pandas |
|---|---:|---:|
| pandas (sve u memoriji) | 0.71 | 1.00× |
| Dask, 1 radnik | 1.52 | 0.47× |
| Dask, 2 radnika | 0.86 | 0.82× |
| Dask, 4 radnika | 0.51 | 1.37× |

![dask](rezultati/dask.png)

Dask sa 1 radnikom je **sporiji** od pandas-a (pokretanje procesa, dijeljenje na particije, slanje rezultata nazad). Tek sa 4 radnika prestigne pandas. To je zaključak sa slajda: za male skupove Dask može biti sporiji zbog režijskih troškova, a isplati se kad podaci ne stanu u memoriju ili kad ima dovoljno jezgara.

**Amdahl:** Dask 1 → 4 radnika daje ubrzanje S = 2.97. Iz `S = 1 / ((1 − p) + p / n)` procijenjeni paralelizabilan dio je p ≈ 0.88, pa je maksimalno teorijsko ubrzanje oko 8.7× bez obzira na broj radnika. Ostalih 12 % (čitanje fajlova, spajanje rezultata) ostaje serijsko.

## Testovi

```
python -m pytest -q      # 7 passed
ruff check .
```

## Kako pokrenuti

```
pip install -r requirements.txt
python profilisanje.py
python mjerenje.py
python podaci.py
python dask_skaliranje.py
```

Folder `podaci/` (oko 100 MB) je u `.gitignore`, pravi se komandom `python podaci.py`.

## Rad sa AI asistentom

Prompti koje sam koristila (Claude):

1. „Imam funkciju za obračun cijene rezervacije iz mini projekta 3. Napravi sporu verziju koja radi nad listom od milion rezervacija u petlji i skriptu koja je mjeri sa timeit i profilira sa cProfile.”
2. „Priložena je spora funkcija i ispis cProfile. Odredi usko grlo i predloži kako da je ubrzam NumPy-jem uz isti rezultat, sa skriptom koja mjeri ubrzanje za više veličina i crta grafik.”
3. „Napravi skriptu koja isti obračun radi nad više Parquet fajlova u pandas-u i u Dask-u sa 1, 2 i 4 radnika, poredi vremena i procijeni paralelizabilan dio po Amdahlovom zakonu.”

Šta sam morala da ispravim ili provjerim:

- Docstring u `podaci.py` pominjao je funkciju `napravi_rezervacije` koja ne postoji – ispravljeno na stvarna imena.
- Prva verzija je zaokruživala iznos na 2 decimale u svakom redu, i u petlji (`round`) i u NumPy-ju (`np.round`). Provjera je pala: 8 123 od milion redova se razlikovalo za 1 cent jer te dvije funkcije drugačije rješavaju granične slučajeve, pa su se i zbirovi razlikovali za nekoliko eura. Zaokruživanje sam pomjerila na kraj, na ukupne iznose – tek onda su rezultati stvarno isti.
- Poređenje pandas i Dask rezultata padalo je zbog različitog tipa indeksa (string dtype), iako su vrijednosti iste – dodato `check_index_type=False`.
- Formula za Amdahla daje besmislen negativan procenat ako više radnika ne donese ubrzanje – dodata provjera.
- Dask sa 1 radnikom je bio sporiji od pandas-a; prvo sam mislila da je greška, ali je to očekivano ponašanje za ovoliki skup (slajd 18, N8).

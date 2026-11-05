# Mini projekat 1 – refaktoring obrade rezervacija

Krenula sam od klase UpravljanjeRezervacijama sa predavanja. Ona je radila sve odjednom:
čitala CSV, računala iznose, upisivala izvještaj u fajl i slala mejl (print). To krši
princip S jer ima više razloga za promjenu, a krši i D jer sama otvara fajl pa se ne može
testirati bez pravog fajla.

Razdvojila sam je na više fajlova:

- rezervacija.py – dataclass Rezervacija, zna samo svoj iznos
- ugovori.py – dva Protocol-a: CitacRezervacija (ima procitaj) i Izvjestaj (ima objavi)
- citaci.py – CsvCitac čita iz fajla, ListaCitac vraća gotovu listu (koristim ga u testovima)
- izvjestaji.py – TekstualniIzvjestaj piše u fajl, EkranIzvjestaj ispisuje, ProbniIzvjestaj pamti šta je dobio (za testove)
- obracun.py – Obracun dobija čitač i izvještaj kroz konstruktor i samo ih poveže
- test_obracun.py – 5 testova, tri od njih sa ListaCitac umjesto fajla

Prednost ovakve podjele je što se Obracun ne mora dirati kad se nešto promijeni jer ako bi se
rezervacije ubuduće čitale iz baze umjesto iz CSV-a, dovoljno je napisati novu klasu sa
metodom procitaj() i proslijediti je Obracunu.

## Pokretanje

```
pytest -q
ruff check . && ruff format .
```

## Prompt koji sam koristila

```
Uloga: iskusni softverski arhitekta.
Zadatak: analizirati priloženi Python kod.
1. Navesti narušene SOLID principe, sa brojem linije.
2. Objasniti praktičnu posljedicu svakog narušavanja.
3. Predložiti refaktoring uz kratak primjer.
4. Predložiti tri testa koja potvrđuju da se ponašanje nije promijenilo.
Ograničenje: ne uvoditi apstrakcije koje problem ne zahtijeva.
```

## Šta sam mijenjala u odnosu na prijedlog AI-ja

- AI je u CsvCitac predložio list comprehension u jednom dugom redu, prepisala sam ga kao običnu petlju da mi bude čitljivije.
- Klasu za test je nazvao TestIzvjestaj, pytest je to pokušao pokrenuti kao test pa sam je preimenovala u ProbniIzvjestaj.
- Predložio je i main.py za pokretanje, izbacila sam ga jer zadatak traži samo klase i testove.
- Slanje mejla sam zamijenila ispisom na ekran (EkranIzvjestaj) jer pravi mejl nije dio zadatka.
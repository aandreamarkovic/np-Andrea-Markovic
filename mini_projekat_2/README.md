# Mini projekat 2 – mini okvir za ML eksperimente

U ovom projektu sam napravila mali okvir koji učitava iris skup podataka, trenira model iz scikit-learn-a i računa rezultat. Fokus nije bio na samim modelima, nego na tome kako povezati dijelove programa tako da se mogu lako zamijeniti i testirati.

## Struktura projekta

Svaki šablon sam izdvojila u poseban fajl:

- **modeli.py – Factory:** modeli se čuvaju u dict-u `MODELI`. Dekorator `@registruj("knn")` dodaje klasu u taj dict, a `napravi_model("knn")` pravi model. Ako naziv ne postoji, funkcija baca `ValueError`.
- **metrike.py – Strategy:** tačnost, F1 i preciznost su obične funkcije u dict-u `METRIKE`. Funkcija `evaluiraj(y, p, "f1")` bira koju će metriku koristiti.
- **pracenje.py – Observer:** `Trener` čuva pretplatnike i obavještava ih kada se nešto završi. `IspisRezultata` ispisuje rezultat, `CuvanjeNajboljeg` pamti najbolji model, a `ProbniPretplatnik` bilježi događaje za testove.
- **mjerenje.py – Decorator:** dekorator `@mjeri_vrijeme` mjeri koliko je trajalo izvršavanje funkcije i ispisuje vrijeme.
- **eksperiment.py – Template Method:** metoda `pokreni()` određuje redoslijed: učitavanje podataka, podjela, trening i evaluacija. Podklase `LinearniEksperiment`, `StabloEksperiment` i `KnnEksperiment` mijenjaju samo metodu `naziv_modela()`.
- **demo.py:** pokreće sva tri eksperimenta i ispisuje koji je imao najbolji rezultat.
- **test_okvir.py:** sadrži 10 pytest testova, po dva za svaki šablon.

Šabloni su povezani kroz klasu `Eksperiment`. Metoda `treniraj()` dobija model preko Factory-ja, a dekorator mjeri vrijeme treninga. Preko `Trenera` se šalju obavještenja pretplatnicima. Kod evaluacije se iz dict-a bira metrika koju želimo koristiti.

## Dijagram klasa

```mermaid
classDiagram
    class Eksperiment {
        <<abstract>>
        +pokreni() float
        +ucitaj()
        +podijeli(X, y)
        +treniraj(X, y)
        +evaluiraj(model, X, y) float
        +naziv_modela()* str
    }
    class LinearniEksperiment
    class StabloEksperiment
    class KnnEksperiment
    Eksperiment <|-- LinearniEksperiment
    Eksperiment <|-- StabloEksperiment
    Eksperiment <|-- KnnEksperiment

    class Trener {
        +pretplati(p)
        +objavi(dogadjaj, podaci)
    }
    class Pretplatnik {
        <<Protocol>>
        +obavijesti(dogadjaj, podaci)
    }
    class IspisRezultata
    class CuvanjeNajboljeg
    class ProbniPretplatnik
    Pretplatnik <|.. IspisRezultata
    Pretplatnik <|.. CuvanjeNajboljeg
    Pretplatnik <|.. ProbniPretplatnik
    Trener o-- Pretplatnik
    Eksperiment --> Trener : Observer

    class MODELI {
        <<Factory>>
        +registruj(naziv)
        +napravi_model(naziv)
    }
    class METRIKE {
        <<Strategy>>
        +evaluiraj(y, p, metrika)
    }
    class mjeri_vrijeme {
        <<Decorator>>
    }
    Eksperiment --> MODELI : treniraj()
    Eksperiment --> METRIKE : evaluiraj()
    Eksperiment --> mjeri_vrijeme : dekorator
```

## Pokretanje

Potrebne biblioteke se instaliraju komandom:

```bash
pip install scikit-learn pytest ruff
```

Demo, testovi i provjera koda pokreću se ovako:

```bash
python demo.py
pytest -q
ruff check .
ruff format .
```

## Prompt koji sam koristila

```text
Pogledaj priloženi Python kod i analiziraj ga iz ugla softverske arhitekture.

1. Koji GoF šabloni se već koriste u kodu?
2. Gdje bi neki šablon smanjio ponavljanje ili olakšao testiranje?
3. Za svaki prijedlog objasni šta se dobija i koliko dodatno komplikuje kod.

Nemoj predlagati šablon tamo gdje je dovoljna obična funkcija.
```

## Šta sam promijenila u odnosu na prijedlog AI-ja

- AI je za metrike predložio klase sa `Protocol`-om, slično kao za čitače u prvom mini projektu. Pošto metrike nemaju stanje, ostavila sam obične funkcije u dict-u, kao što smo radili na predavanju.
- Predložio je i da se javlja poslije svakog prolaza kroz podatke, kao kod Keras callback-a. To nema smisla za sklearn modele jer se treniraju odjednom, pa sam ostavila dva događaja: `kraj_treninga` i `kraj_evaluacije`.
- U prvoj verziji dekoratora nije bilo `functools.wraps`, pa se umjesto naziva funkcije ispisivalo `omotac`. Dodala sam `wraps` da se sačuva pravo ime funkcije.
- Prvi testovi su svaki put pokretali pravi trening. To sam ostavila samo u testu `test_template_method_na_iris`. U ostalim testovima provjeravam pojedinačne dijelove bez treninga, a za događaje koristim `ProbniPretplatnik`.
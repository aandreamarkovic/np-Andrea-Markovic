from sklearn.base import BaseEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

MODELI: dict[str, type[BaseEstimator]] = {}


def registruj(naziv: str):
    def dekorator(klasa: type[BaseEstimator]) -> type[BaseEstimator]:
        MODELI[naziv] = klasa
        return klasa

    return dekorator


@registruj("linearni")
class Linearni(LogisticRegression):
    def __init__(self) -> None:
        super().__init__(max_iter=1000)


@registruj("stablo")
class Stablo(DecisionTreeClassifier):
    def __init__(self) -> None:
        super().__init__(random_state=0)


@registruj("knn")
class Knn(KNeighborsClassifier):
    def __init__(self) -> None:
        super().__init__(n_neighbors=5)


def napravi_model(naziv: str) -> BaseEstimator:
    kljuc = naziv.strip().lower()
    if kljuc not in MODELI:
        poznati = ", ".join(sorted(MODELI))
        raise ValueError(f"Nepoznat model '{naziv}'. Dostupni: {poznati}")
    return MODELI[kljuc]()

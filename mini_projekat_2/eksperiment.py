from abc import ABC, abstractmethod

from sklearn.base import BaseEstimator
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

from metrike import evaluiraj
from mjerenje import mjeri_vrijeme
from modeli import napravi_model
from pracenje import Trener


class Eksperiment(ABC):
    def __init__(self, trener: Trener, metrika: str = "tacnost") -> None:
        self.trener = trener
        self.metrika = metrika

    def pokreni(self) -> float:
        X, y = self.ucitaj()
        X_tr, X_te, y_tr, y_te = self.podijeli(X, y)
        model = self.treniraj(X_tr, y_tr)
        rezultat = self.evaluiraj(model, X_te, y_te)
        self.trener.objavi(
            "kraj_evaluacije",
            {
                "model": self.naziv_modela(),
                "metrika": self.metrika,
                "rezultat": rezultat,
            },
        )
        return rezultat

    def ucitaj(self):
        podaci = load_iris()
        return podaci.data, podaci.target

    def podijeli(self, X, y):
        return train_test_split(X, y, test_size=0.3, random_state=42)

    @abstractmethod
    def naziv_modela(self) -> str: ...

    @mjeri_vrijeme
    def treniraj(self, X, y) -> BaseEstimator:
        model = napravi_model(self.naziv_modela())
        model.fit(X, y)
        self.trener.objavi("kraj_treninga", {"model": self.naziv_modela()})
        return model

    def evaluiraj(self, model: BaseEstimator, X, y) -> float:
        return evaluiraj(list(y), list(model.predict(X)), self.metrika)


class LinearniEksperiment(Eksperiment):
    def naziv_modela(self) -> str:
        return "linearni"


class StabloEksperiment(Eksperiment):
    def naziv_modela(self) -> str:
        return "stablo"


class KnnEksperiment(Eksperiment):
    def naziv_modela(self) -> str:
        return "knn"

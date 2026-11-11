from collections.abc import Callable

from sklearn.metrics import accuracy_score, f1_score, precision_score

Metrika = Callable[[list[int], list[int]], float]


def tacnost(y: list[int], p: list[int]) -> float:
    return float(accuracy_score(y, p))


def f1(y: list[int], p: list[int]) -> float:
    return float(f1_score(y, p, average="macro"))


def preciznost(y: list[int], p: list[int]) -> float:
    return float(precision_score(y, p, average="macro", zero_division=0))


METRIKE: dict[str, Metrika] = {
    "tacnost": tacnost,
    "f1": f1,
    "preciznost": preciznost,
}


def evaluiraj(y: list[int], p: list[int], metrika: str = "tacnost") -> float:
    if metrika not in METRIKE:
        poznate = ", ".join(sorted(METRIKE))
        raise ValueError(f"Nepoznata metrika '{metrika}'. Dostupne: {poznate}")
    return METRIKE[metrika](y, p)

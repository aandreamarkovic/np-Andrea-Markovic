from typing import Protocol


class Pretplatnik(Protocol):
    def obavijesti(self, dogadjaj: str, podaci: dict) -> None: ...


class Trener:
    def __init__(self) -> None:
        self.pretplatnici: list[Pretplatnik] = []

    def pretplati(self, p: Pretplatnik) -> None:
        self.pretplatnici.append(p)

    def objavi(self, dogadjaj: str, podaci: dict) -> None:
        for p in self.pretplatnici:
            p.obavijesti(dogadjaj, podaci)


class IspisRezultata:
    def obavijesti(self, dogadjaj: str, podaci: dict) -> None:
        print(f"[{dogadjaj}] {podaci}")


class CuvanjeNajboljeg:
    def __init__(self) -> None:
        self.najbolji_model: str | None = None
        self.najbolji_rezultat: float = -1.0

    def obavijesti(self, dogadjaj: str, podaci: dict) -> None:
        if (
            dogadjaj == "kraj_evaluacije"
            and podaci["rezultat"] > self.najbolji_rezultat
        ):
            self.najbolji_rezultat = podaci["rezultat"]
            self.najbolji_model = podaci["model"]


class ProbniPretplatnik:
    def __init__(self) -> None:
        self.dogadjaji: list[tuple[str, dict]] = []

    def obavijesti(self, dogadjaj: str, podaci: dict) -> None:
        self.dogadjaji.append((dogadjaj, podaci))

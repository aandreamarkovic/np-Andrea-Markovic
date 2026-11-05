from pathlib import Path


class TekstualniIzvjestaj:
    def __init__(self, putanja: Path) -> None:
        self.putanja = putanja

    def objavi(self, iznosi: list[float]) -> None:
        self.putanja.write_text(str(iznosi), encoding="utf-8")


class EkranIzvjestaj:
    def objavi(self, iznosi: list[float]) -> None:
        print("Ukupno:", sum(iznosi))


class ProbniIzvjestaj:
    def __init__(self) -> None:
        self.objavljeno: list[float] = []

    def objavi(self, iznosi: list[float]) -> None:
        self.objavljeno = iznosi

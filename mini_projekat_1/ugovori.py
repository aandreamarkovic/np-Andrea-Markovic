from typing import Protocol

from rezervacija import Rezervacija


class CitacRezervacija(Protocol):
    def procitaj(self) -> list[Rezervacija]: ...


class Izvjestaj(Protocol):
    def objavi(self, iznosi: list[float]) -> None: ...

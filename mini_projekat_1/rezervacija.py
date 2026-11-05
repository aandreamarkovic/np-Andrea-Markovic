from dataclasses import dataclass


@dataclass(frozen=True)
class Rezervacija:
    gost: str
    noci: int
    cijena_noci: float

    @property
    def iznos(self) -> float:
        return self.noci * self.cijena_noci

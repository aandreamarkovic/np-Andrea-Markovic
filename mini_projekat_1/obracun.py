from ugovori import CitacRezervacija, Izvjestaj


class Obracun:
    def __init__(self, citac: CitacRezervacija, izvjestaj: Izvjestaj) -> None:
        self.citac = citac
        self.izvjestaj = izvjestaj

    def izracunaj(self) -> list[float]:
        iznosi = []
        for r in self.citac.procitaj():
            iznosi.append(r.iznos)
        return iznosi

    def pokreni(self) -> list[float]:
        iznosi = self.izracunaj()
        self.izvjestaj.objavi(iznosi)
        return iznosi

from eksperiment import KnnEksperiment, LinearniEksperiment, StabloEksperiment
from pracenje import CuvanjeNajboljeg, IspisRezultata, Trener

if __name__ == "__main__":
    trener = Trener()
    najbolji = CuvanjeNajboljeg()
    trener.pretplati(IspisRezultata())
    trener.pretplati(najbolji)

    for Klasa in (LinearniEksperiment, StabloEksperiment, KnnEksperiment):
        Klasa(trener, metrika="tacnost").pokreni()

    print(f"Najbolji: {najbolji.najbolji_model} ({najbolji.najbolji_rezultat:.3f})")

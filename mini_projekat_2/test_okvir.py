import pytest

from eksperiment import Eksperiment, KnnEksperiment
from metrike import evaluiraj
from mjerenje import mjeri_vrijeme
from modeli import MODELI, napravi_model
from pracenje import CuvanjeNajboljeg, ProbniPretplatnik, Trener


def test_factory_pravi_sva_tri_modela():
    for naziv in ("linearni", "stablo", "knn"):
        model = napravi_model(naziv)
        assert hasattr(model, "fit") and hasattr(model, "predict")


def test_factory_nepoznat_naziv_jasna_greska():
    with pytest.raises(ValueError, match="Nepoznat model 'xgboost'"):
        napravi_model("xgboost")


def test_factory_registar_sadrzi_tri_modela():
    assert set(MODELI) == {"linearni", "stablo", "knn"}


def test_strategy_tacnost_i_f1():
    y = [0, 1, 2, 0, 1, 2]
    p = [0, 1, 2, 0, 1, 1]
    assert evaluiraj(y, p, "tacnost") == pytest.approx(5 / 6)
    assert 0.0 < evaluiraj(y, p, "f1") < 1.0


def test_strategy_nepoznata_metrika():
    with pytest.raises(ValueError, match="Nepoznata metrika"):
        evaluiraj([0], [0], "rmse")


def test_observer_javlja_pretplatnicima():
    trener = Trener()
    p = ProbniPretplatnik()
    trener.pretplati(p)
    trener.objavi("kraj_treninga", {"model": "knn"})
    assert p.dogadjaji == [("kraj_treninga", {"model": "knn"})]


def test_observer_cuva_najbolji():
    cuvar = CuvanjeNajboljeg()
    cuvar.obavijesti("kraj_evaluacije", {"model": "knn", "rezultat": 0.9})
    cuvar.obavijesti("kraj_evaluacije", {"model": "stablo", "rezultat": 0.8})
    assert cuvar.najbolji_model == "knn"


def test_decorator_vraca_rezultat_i_cuva_ime(capsys):
    @mjeri_vrijeme
    def saberi(a, b):
        return a + b

    assert saberi(2, 3) == 5
    assert saberi.__name__ == "saberi"
    assert "saberi:" in capsys.readouterr().out


def test_template_method_na_iris():
    trener = Trener()
    p = ProbniPretplatnik()
    trener.pretplati(p)
    rezultat = KnnEksperiment(trener).pokreni()
    assert 0.9 <= rezultat <= 1.0
    assert [d for d, _ in p.dogadjaji] == ["kraj_treninga", "kraj_evaluacije"]


def test_template_method_ne_moze_bez_podklase():
    with pytest.raises(TypeError):
        Eksperiment(Trener())

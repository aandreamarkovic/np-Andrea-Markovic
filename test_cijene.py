from cijene import prosjecna_cijena


def test_prosjek(tmp_path):
    p = tmp_path / "r.csv"
    p.write_text("gost,noci,cijena_noci\nAna,2,100\nMarko,2,50\n")
    assert prosjecna_cijena(p) == 75.0

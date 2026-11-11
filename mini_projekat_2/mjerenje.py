import time
from functools import wraps


def mjeri_vrijeme(fn):
    @wraps(fn)
    def omotac(*args, **kwargs):
        pocetak = time.perf_counter()
        rezultat = fn(*args, **kwargs)
        trajanje = time.perf_counter() - pocetak
        print(f"{fn.__name__}: {trajanje:.4f}s")
        return rezultat

    return omotac

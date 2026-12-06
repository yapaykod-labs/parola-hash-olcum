import os
import statistics
import time
from argon2.low_level import hash_secret_raw, Type

HEDEF_MS = 250
EN_FAZLA_TUR = 40
tuz = os.urandom(16)


def sure_olc(bellek_kib: int, tur: int) -> float:
    sureler = []
    for _ in range(7):
        t0 = time.perf_counter()
        hash_secret_raw(b"olcum-parolasi", tuz, time_cost=tur,
                        memory_cost=bellek_kib, parallelism=1,
                        hash_len=32, type=Type.ID)
        sureler.append(time.perf_counter() - t0)
    return statistics.median(sureler) * 1000


for bellek_mib in (64, 128, 256):
    tur = 1
    sure = sure_olc(bellek_mib * 1024, tur)
    while sure < HEDEF_MS and tur < EN_FAZLA_TUR:
        tur += 1
        sure = sure_olc(bellek_mib * 1024, tur)  # karar da çıktı da aynı medyandan
    not_ = "" if sure >= HEDEF_MS else f"  (hedefe {EN_FAZLA_TUR} turda ulaşılamadı, belleği artır)"
    print(f"bellek={bellek_mib:>4} MiB  t={tur:>2}  ->  {sure:6.1f} ms{not_}")

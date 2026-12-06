import os
import statistics
import time
from argon2.low_level import hash_secret_raw, Type

tuz = os.urandom(16)
for p in (1, 4):
    sureler = []
    for _ in range(7):
        t0 = time.perf_counter()
        hash_secret_raw(b"olcum-parolasi", tuz, time_cost=12, memory_cost=64 * 1024,
                        parallelism=p, hash_len=32, type=Type.ID)
        sureler.append(time.perf_counter() - t0)
    print(f"m=64 MiB t=12 p={p}: medyan {statistics.median(sureler) * 1000:6.1f} ms")

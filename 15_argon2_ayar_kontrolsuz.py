# karşılaştırma: aynı t=300 kaydı ayar kontrolü olmadan verify'a giderse
import time
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
ph = PasswordHasher()
k = ph.hash("x").replace(",t=3,", ",t=300,")
t0 = time.perf_counter()
try:
    ph.verify(k, "x")
except VerifyMismatchError:
    pass
print(f"kontrolsüz verify: {(time.perf_counter() - t0) * 1000:.0f} ms")

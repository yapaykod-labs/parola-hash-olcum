import hashlib, os, time
import bcrypt
from argon2.low_level import hash_secret_raw, Type

parola = b"kedi1234"
tuz = os.urandom(16)

adaylar = {
    "MD5": lambda: hashlib.md5(parola).digest(),
    "SHA-256": lambda: hashlib.sha256(tuz + parola).digest(),
    "PBKDF2-SHA256 (600.000 tur)": lambda: hashlib.pbkdf2_hmac("sha256", parola, tuz, 600_000),
    "bcrypt (cost 12)": lambda: bcrypt.hashpw(parola, bcrypt.gensalt(rounds=12)),
    "scrypt (N=2^17, r=8, p=1)": lambda: hashlib.scrypt(parola, salt=tuz, n=2**17, r=8, p=1, maxmem=256 * 1024 * 1024),
    "Argon2id (19 MiB, t=2, p=1)": lambda: hash_secret_raw(parola, tuz, time_cost=2, memory_cost=19456, parallelism=1, hash_len=32, type=Type.ID),
}

for ad, islev in adaylar.items():
    islev()  # ısınma
    sayi, baslangic = 0, time.perf_counter()
    while time.perf_counter() - baslangic < 2.0:
        islev()
        sayi += 1
    sure = (time.perf_counter() - baslangic) / sayi
    print(f"{ad:30} {sure * 1000:10.4f} ms   saniyede {1 / sure:>14,.0f} tahmin")

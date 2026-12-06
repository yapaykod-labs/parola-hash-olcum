"""02_hiz_karsilastirma.py'deki altı yöntemin tek tek ölçümleri.

Her yöntem için 30 örnek alınır. Yavaş yöntemlerde her örnek tek bir hash,
MD5 ve SHA-256'da her örnek 10.000 hash'in ortalamasıdır (tek çağrı ölçülemeyecek kadar kısa).
Çıktı: sonuclar/ham_sonuclar.csv ve sonuclar/ham_sonuclar.json
"""
import csv, hashlib, json, os, platform, ssl, statistics, sys, time
from importlib.metadata import version

import bcrypt
from argon2.low_level import hash_secret_raw, Type

parola = b"kedi1234"
tuz = os.urandom(16)
ORNEK = 30

adaylar = {
    "MD5": (lambda: hashlib.md5(parola).digest(), 10_000),
    "SHA-256": (lambda: hashlib.sha256(tuz + parola).digest(), 10_000),
    "PBKDF2-SHA256 (600.000 tur)": (lambda: hashlib.pbkdf2_hmac("sha256", parola, tuz, 600_000), 1),
    "bcrypt (cost 12)": (lambda: bcrypt.hashpw(parola, bcrypt.gensalt(rounds=12)), 1),
    "scrypt (N=2^17, r=8, p=1)": (lambda: hashlib.scrypt(parola, salt=tuz, n=2**17, r=8, p=1, maxmem=256 * 1024 * 1024), 1),
    "Argon2id (19 MiB, t=2, p=1)": (lambda: hash_secret_raw(parola, tuz, time_cost=2, memory_cost=19456, parallelism=1, hash_len=32, type=Type.ID), 1),
}

def yuzdelik(degerler, p):
    s = sorted(degerler)
    return s[min(len(s) - 1, round(p / 100 * (len(s) - 1)))]

satirlar, ozet = [], {}
for ad, (islev, tekrar) in adaylar.items():
    islev()  # ısınma
    ornekler = []
    for i in range(ORNEK):
        t0 = time.perf_counter()
        for _ in range(tekrar):
            islev()
        ms = (time.perf_counter() - t0) / tekrar * 1000
        ornekler.append(ms)
        satirlar.append({"yontem": ad, "ornek": i + 1, "cagri_basina_ms": round(ms, 6), "ornekteki_cagri": tekrar})
    ozet[ad] = {"medyan_ms": round(statistics.median(ornekler), 4), "p95_ms": round(yuzdelik(ornekler, 95), 4),
                "en_az_ms": round(min(ornekler), 4), "en_cok_ms": round(max(ornekler), 4)}
    o = ozet[ad]
    print(f"{ad:30} medyan {o['medyan_ms']:10.4f} ms  p95 {o['p95_ms']:10.4f} ms  aralık {o['en_az_ms']:.4f}-{o['en_cok_ms']:.4f}")

ortam = {"python": sys.version.split()[0], "openssl": ssl.OPENSSL_VERSION, "isletim_sistemi": platform.platform(terse=True),
         "mantiksal_cekirdek": os.cpu_count(),
         "paketler": {p: version(p) for p in ("argon2-cffi", "argon2-cffi-bindings", "bcrypt", "psutil")}}
os.makedirs("sonuclar", exist_ok=True)
with open("sonuclar/ham_sonuclar.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
    w.writeheader(); w.writerows(satirlar)
with open("sonuclar/ham_sonuclar.json", "w", encoding="utf-8") as f:
    json.dump({"ortam": ortam, "ozet": ozet, "ornekler": satirlar}, f, ensure_ascii=False, indent=2)
print("yazıldı: sonuclar/ham_sonuclar.csv, sonuclar/ham_sonuclar.json")

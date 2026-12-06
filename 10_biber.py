import base64
import hashlib
import hmac
import os
import bcrypt

# Ortam değişkeninden ya da bir gizli anahtar kasasından gelir
BIBER = os.environ.get("PAROLA_BIBERI", "").encode()
if not BIBER:
    raise SystemExit("PAROLA_BIBERI tanımlı değil, uygulama başlatılmadı")

def on_isle(parola: str) -> bytes:
    ozet = hmac.new(BIBER, parola.encode("utf-8"), hashlib.sha384).digest()
    return base64.b64encode(ozet)  # 64 bayt, içinde NUL yok

def kaydet(parola: str) -> bytes:
    return bcrypt.hashpw(on_isle(parola), bcrypt.gensalt(rounds=12))

def dogrula(parola: str, kayit: bytes) -> bool:
    return bcrypt.checkpw(on_isle(parola), kayit)

uzun = "AğaçlarınÇiçekleriBahardaÜşüşürGöğsümüzŞişerdi" * 3
kayit = kaydet(uzun)
print(len(uzun.encode()), "baytlık parola ->", len(on_isle(uzun)), "bayt")
print(dogrula(uzun, kayit), dogrula(uzun[:-1], kayit))

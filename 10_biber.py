import base64
import hashlib
import hmac
import os
import re
import bcrypt

# Ortam değişkeninden ya da bir gizli anahtar kasasından gelir
BIBER = os.environ.get("PAROLA_BIBERI", "").encode()
if len(BIBER) < 32:
    raise SystemExit("PAROLA_BIBERI tanımlı değil ya da 32 bayttan kısa, uygulama başlatılmadı")
KAYIT_BICIMI = re.compile(rb"\$2b\$1[0-4]\$[./A-Za-z0-9]{53}")  # bizim ürettiğimiz biçim, maliyet 10-14

def on_isle(parola: str) -> bytes:
    ozet = hmac.new(BIBER, parola.encode("utf-8"), hashlib.sha384).digest()
    return base64.b64encode(ozet)  # 64 bayt, içinde NUL yok

def kaydet(parola: str) -> bytes:
    return bcrypt.hashpw(on_isle(parola), bcrypt.gensalt(rounds=12))

def dogrula(parola: str, kayit: bytes) -> bool:
    if not isinstance(kayit, bytes) or not KAYIT_BICIMI.fullmatch(kayit):
        return False  # bozuk kayıt ya da kabul ettiğimiz maliyet aralığının dışı
    return bcrypt.checkpw(on_isle(parola), kayit)

uzun = "AğaçlarınÇiçekleriBahardaÜşüşürGöğsümüzŞişerdi" * 3
kayit = kaydet(uzun)
print(len(uzun.encode()), "baytlık parola ->", len(on_isle(uzun)), "bayt")
print(dogrula(uzun, kayit), dogrula(uzun[:-1], kayit))
print(dogrula(uzun, b"bozuk"), dogrula(uzun, kayit.replace(b"$12$", b"$31$")))

import base64
import binascii
import hashlib
import hmac
import secrets

TUR = 600_000
TUR_ALT, TUR_UST = 100_000, 2_000_000  # kayıtta kabul edilen tur aralığı (üst sınır bu makinede ~0,5 s)
KAYIT_UST = 200  # bu biçimdeki bir kayıt ~100 karakter; çok daha uzunu ayrıştırmaya bile girme


def kaydet(parola: str) -> str:
    tuz = secrets.token_bytes(16)
    ozet = hashlib.pbkdf2_hmac("sha256", parola.encode("utf-8"), tuz, TUR)
    b64 = lambda b: base64.b64encode(b).decode()
    return f"pbkdf2_sha256${TUR}${b64(tuz)}${b64(ozet)}"


def coz(kayit: str) -> tuple[int, bytes, bytes]:
    """Kaydı ayrıştırır; bozuk ya da beklenmedik kayıtta ValueError fırlatır."""
    if not isinstance(kayit, str) or len(kayit) > KAYIT_UST:
        raise ValueError("kayıt türü ya da uzunluğu beklenmedik")
    parcalar = kayit.split("$")
    if len(parcalar) != 4 or parcalar[0] != "pbkdf2_sha256":
        raise ValueError("bilinmeyen kayıt biçimi")
    tur = parcalar[1]
    if not (tur.isascii() and tur.isdigit()) or not TUR_ALT <= int(tur) <= TUR_UST:
        raise ValueError("tur sayısı izin verilen aralıkta değil")
    try:
        tuz = base64.b64decode(parcalar[2], validate=True)
        ozet = base64.b64decode(parcalar[3], validate=True)
    except binascii.Error:
        raise ValueError("geçersiz base64") from None
    if len(tuz) != 16 or len(ozet) != 32:
        raise ValueError("tuz ya da özet uzunluğu hatalı")
    return int(tur), tuz, ozet


def dogrula(parola: str, kayit: str) -> bool:
    try:
        tur, tuz, ozet = coz(kayit)
    except ValueError as hata:
        print("  bozuk kayıt reddedildi:", hata)  # gerçek uygulamada uyarı olarak logla
        return False
    try:
        parola_b = parola.encode("utf-8")
    except (AttributeError, UnicodeEncodeError):
        return False  # str olmayan ya da UTF-8'e çevrilemeyen girdi
    yeni = hashlib.pbkdf2_hmac("sha256", parola_b, tuz, tur)
    return hmac.compare_digest(yeni, ozet)


kayit = kaydet("Boğaziçi-1973")
print(kayit)
print(dogrula("Boğaziçi-1973", kayit), dogrula("Bogazici-1973", kayit))

bozuklar = [
    kayit.replace("$600000$", "$900000000$"),     # tur sayısı şişirilmiş
    kayit[:-6],                                   # özet kırpılmış
    kayit.replace("pbkdf2_sha256", "pbkdf2_sha1"),  # beklenmeyen algoritma
    "pbkdf2_sha256$600000$!!!$???",               # base64 değil
    None,                                         # boş (NULL) sütun
]
for b in bozuklar:
    print(dogrula("Boğaziçi-1973", b))

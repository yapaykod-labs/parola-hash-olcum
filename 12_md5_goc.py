import hashlib
import hmac
import re
import sqlite3
import time
from argon2 import PasswordHasher, Type, extract_parameters
from argon2.exceptions import VerificationError, InvalidHashError

ph = PasswordHasher()
SARMAL = "md5+"  # sarmalanmış kayıtların öneki

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE uyeler (ad TEXT PRIMARY KEY, ozet TEXT)")
# Eski sistemden kalan tuzsuz MD5 kayıtları
for ad, parola in [("ayse", "deniz1990"), ("mert", "Galata!34")]:
    db.execute("INSERT INTO uyeler VALUES (?, ?)", (ad, hashlib.md5(parola.encode()).hexdigest()))

def md5_hex(parola: str) -> str:
    return hashlib.md5(parola.encode()).hexdigest()

def ham_md5_mu(kayit: str) -> bool:
    return re.fullmatch(r"[0-9a-fA-F]{32}", kayit) is not None

def ayar_makul(kayit: str) -> bool:
    # kayıttaki ayarlar bizim sınırlarımızı aşıyorsa hesaplamaya hiç girme
    if len(kayit) > 200:
        return False
    try:
        p = extract_parameters(kayit)
    except InvalidHashError:
        return False
    return p.type is Type.ID and p.memory_cost <= 256 * 1024 and p.time_cost <= 16 and p.parallelism <= 8

# 1. adım: herkesi tek seferde sarmala, düz MD5 tablodan silinsin
def sarmala():
    # büyük tabloda satırları parça parça oku (ör. WHERE ad > ? ORDER BY ad LIMIT 1000)
    for ad, eski in db.execute("SELECT ad, ozet FROM uyeler").fetchall():
        if not isinstance(eski, str) or not ham_md5_mu(eski):
            continue  # zaten sarmalanmış, Argon2id ya da bozuk: yeniden çalıştırınca ikinci kez sarmalama
        yeni = SARMAL + ph.hash(eski.lower())  # pahalı hesap, yazma işleminin dışında
        # yalnızca hâlâ aynı düz MD5 duruyorsa değiştir (bu arada parolasını değiştireni ezme)
        db.execute("UPDATE uyeler SET ozet = ? WHERE ad = ? AND ozet = ?", (yeni, ad, eski))
        db.commit()  # kısa işlem: girişler tabloyu beklemesin

sarmala()
sarmala()  # yarıda kalıp yeniden başlatılmış gibi: kimseye dokunmamalı

# 2. adım: giriş sırasında doğrula, gerekiyorsa tam yeniden hash'le
def giris(ad: str, parola: str) -> bool:
    satir = db.execute("SELECT ozet FROM uyeler WHERE ad = ?", (ad,)).fetchone()
    if satir is None or not isinstance(satir[0], str):
        ph.hash(parola)  # olmayan kullanıcıda (ya da bozuk kayıtta) da benzer süre harca
        return False
    kayit = satir[0]
    if ham_md5_mu(kayit):
        # göç bu satıra henüz gelmedi: kullanıcıyı kilitleme, doğrula ve doğrudan yükselt
        if not hmac.compare_digest(md5_hex(parola), kayit.lower()):
            return False
        db.execute("UPDATE uyeler SET ozet = ? WHERE ad = ? AND ozet = ?", (ph.hash(parola), ad, kayit))
        db.commit()
        return True
    sarmal = kayit.startswith(SARMAL)
    argon_kaydi = kayit.removeprefix(SARMAL)
    if not ayar_makul(argon_kaydi):
        return False
    girdi = md5_hex(parola) if sarmal else parola
    try:
        ph.verify(argon_kaydi, girdi)
    except (VerificationError, InvalidHashError):
        return False
    if sarmal or ph.check_needs_rehash(kayit):
        # kayıt okuduğumuzdan beri değişmediyse güncelle (araya parola değişikliği girdiyse ezme)
        db.execute("UPDATE uyeler SET ozet = ? WHERE ad = ? AND ozet = ?", (ph.hash(parola), ad, kayit))
        db.commit()
    return True

print("yanlış parola:", giris("ayse", "deniz1991"))
print("doğru parola :", giris("ayse", "deniz1990"))
for ad, ozet in db.execute("SELECT ad, ozet FROM uyeler"):
    print(ad, ozet[:32] + "...")
print("tekrar giriş :", giris("ayse", "deniz1990"))
print("mert (1. adım iki kez çalıştı):", giris("mert", "Galata!34"))

# göç sırasında henüz sarmalanmamış bir hesap
db.execute("INSERT INTO uyeler VALUES (?, ?)", ("ece", md5_hex("Moda-2003")))
print("ece (henüz düz MD5):", giris("ece", "Moda-2003"))

# kayıttaki tur sayısı 3'ten 300'e çıkarılmış bir hesap
db.execute("INSERT INTO uyeler VALUES (?, ?)", ("can", ph.hash("x").replace(",t=3,", ",t=300,")))
t0 = time.perf_counter()
sonuc = giris("can", "x")
print(f"t=300 kaydı   : {sonuc}, {(time.perf_counter() - t0) * 1000:.0f} ms")

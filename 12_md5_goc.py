import hashlib
import sqlite3
from argon2 import PasswordHasher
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

# 1. adım: herkesi tek seferde sarmala, düz MD5 tablodan silinsin
for ad, eski in db.execute("SELECT ad, ozet FROM uyeler").fetchall():
    # yalnızca hâlâ düz MD5 olan kaydı değiştir (bu arada giriş yapan kullanıcıyı ezme)
    db.execute("UPDATE uyeler SET ozet = ? WHERE ad = ? AND ozet = ?", (SARMAL + ph.hash(eski), ad, eski))
db.commit()

# 2. adım: giriş sırasında doğrula, gerekiyorsa tam yeniden hash'le
def giris(ad: str, parola: str) -> bool:
    satir = db.execute("SELECT ozet FROM uyeler WHERE ad = ?", (ad,)).fetchone()
    if satir is None:
        ph.hash(parola)  # olmayan kullanıcıda da aynı süreyi harca
        return False
    kayit = satir[0]
    sarmal = kayit.startswith(SARMAL)
    girdi = md5_hex(parola) if sarmal else parola
    try:
        ph.verify(kayit.removeprefix(SARMAL), girdi)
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

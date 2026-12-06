# canlı makaledeki eski 1. adım iki kez çalışırsa ne olur
import hashlib, sqlite3
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
ph = PasswordHasher(); SARMAL = "md5+"
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE uyeler (ad TEXT PRIMARY KEY, ozet TEXT)")
db.execute("INSERT INTO uyeler VALUES ('mert', ?)", (hashlib.md5(b"Galata!34").hexdigest(),))
for _ in range(2):
    for ad, eski in db.execute("SELECT ad, ozet FROM uyeler").fetchall():
        db.execute("UPDATE uyeler SET ozet = ? WHERE ad = ? AND ozet = ?", (SARMAL + ph.hash(eski), ad, eski))
kayit = db.execute("SELECT ozet FROM uyeler").fetchone()[0]
try:
    ph.verify(kayit.removeprefix(SARMAL), hashlib.md5(b"Galata!34").hexdigest()); print("eski kod, iki kez: giriş True")
except (VerificationError, InvalidHashError):
    print("eski kod, iki kez: doğru parolayla giriş False (kilitlendi), kayıt:", kayit[:14] + "...")

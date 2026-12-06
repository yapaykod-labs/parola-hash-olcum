"""Yarış senaryosu: giriş kaydı okuduktan sonra kullanıcı parolasını değiştirirse, girişin yeniden hash'i yeni parolayı ezer mi?"""
import sqlite3
from argon2 import PasswordHasher

ph = PasswordHasher()
for kosullu in (False, True):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE uyeler (ad TEXT PRIMARY KEY, ozet TEXT)")
    db.execute("INSERT INTO uyeler VALUES ('ayse', ?)", (ph.hash("eski-parola"),))
    okunan = db.execute("SELECT ozet FROM uyeler WHERE ad='ayse'").fetchone()[0]  # giriş kaydı okudu
    db.execute("UPDATE uyeler SET ozet=? WHERE ad='ayse'", (ph.hash("yeni-parola"),))  # bu arada parola değişti
    if kosullu:
        db.execute("UPDATE uyeler SET ozet=? WHERE ad='ayse' AND ozet=?", (ph.hash("eski-parola"), okunan))
    else:
        db.execute("UPDATE uyeler SET ozet=? WHERE ad='ayse'", (ph.hash("eski-parola"),))
    son = db.execute("SELECT ozet FROM uyeler WHERE ad='ayse'").fetchone()[0]
    try:
        ph.verify(son, "yeni-parola"); sonuc = "yeni parola geçerli (doğru)"
    except Exception:
        sonuc = "YENİ PAROLA KAYBOLDU, eski parola geri geldi"
    print(("koşullu UPDATE (WHERE ozet = okunan)" if kosullu else "koşulsuz UPDATE") + ": " + sonuc)

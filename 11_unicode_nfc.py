import unicodedata
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()
kayitta = "Çiçek2024"                                  # tek kod noktası: Ç, ç
giriste = unicodedata.normalize("NFD", kayitta)        # C + birleşen çengel

print(kayitta == giriste, len(kayitta), len(giriste))
ozet = ph.hash(kayitta)
try:
    ph.verify(ozet, giriste)
    print("eşleşti")
except VerifyMismatchError:
    print("normalizasyonsuz: reddedildi")

def hazirla(parola: str) -> str:
    return unicodedata.normalize("NFC", parola)

ozet = ph.hash(hazirla(kayitta))
print("normalizasyonla:", ph.verify(ozet, hazirla(giriste)))

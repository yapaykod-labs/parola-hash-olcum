import bcrypt

print("bcrypt sürümü:", bcrypt.__version__)
cumle = "ğüşıöç" * 12  # 72 karakter
print("karakter:", len(cumle), "bayt:", len(cumle.encode("utf-8")))

try:
    bcrypt.hashpw(cumle.encode("utf-8"), bcrypt.gensalt())
except ValueError as hata:
    print("Hata:", hata)

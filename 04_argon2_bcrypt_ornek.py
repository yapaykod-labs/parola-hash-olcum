import bcrypt
from argon2 import PasswordHasher

ph = PasswordHasher()
print(ph.hash("menekşe-42"))
print(bcrypt.hashpw("menekşe-42".encode(), bcrypt.gensalt(rounds=12)).decode())
print(ph.hash("menekşe-42") == ph.hash("menekşe-42"))

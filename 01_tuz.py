import hashlib
import os

parola = "galatasaray1905"
print(hashlib.sha256(parola.encode()).hexdigest())
print(hashlib.sha256(parola.encode()).hexdigest())

tuz = os.urandom(16)
print(tuz.hex(), hashlib.sha256(tuz + parola.encode()).hexdigest())

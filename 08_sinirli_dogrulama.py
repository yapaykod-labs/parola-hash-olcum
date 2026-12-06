import asyncio
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

ph = PasswordHasher(time_cost=6, memory_cost=128 * 1024, parallelism=1)
HASH_SINIRI = asyncio.Semaphore(16)  # aynı anda en fazla 16 hash: 16 x 128 MiB = 2 GiB


async def parola_dogru_mu(kayit: str, parola: str) -> bool:
    async with HASH_SINIRI:  # sıra gelene kadar burada bekler, belleğe dokunmaz
        try:
            return await asyncio.to_thread(ph.verify, kayit, parola)
        except (VerificationError, InvalidHashError):
            return False


async def ana():
    kayit = ph.hash("Kadıköy-2024")
    print(await asyncio.gather(parola_dogru_mu(kayit, "Kadıköy-2024"),
                               parola_dogru_mu(kayit, "kadıköy-2024"),
                               parola_dogru_mu("bozuk-kayit", "Kadıköy-2024")))

asyncio.run(ana())

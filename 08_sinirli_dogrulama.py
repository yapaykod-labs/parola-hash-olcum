import asyncio
from concurrent.futures import ThreadPoolExecutor
from argon2 import PasswordHasher, Type, extract_parameters
from argon2.exceptions import InvalidHashError, VerificationError

ph = PasswordHasher(time_cost=6, memory_cost=128 * 1024, parallelism=1)
# Aynı anda en fazla 16 hash. Sınırı havuzun kendisi koyar: istemci bağlantıyı
# koparıp istek iptal edilse bile çalışan hash bitene kadar yer boşalmaz.
HASH_HAVUZU = ThreadPoolExecutor(max_workers=16, thread_name_prefix="hash")


def ayar_makul(kayit: object) -> bool:
    # verify kayıttaki m/t/p değerleriyle hesaplar; bizim sınırlarımızı aşan kaydı baştan reddet
    if not isinstance(kayit, str) or len(kayit) > 200:
        return False
    try:
        p = extract_parameters(kayit)
    except InvalidHashError:
        return False
    return p.type is Type.ID and p.memory_cost <= 128 * 1024 and p.time_cost <= 16 and p.parallelism <= 4


async def parola_dogru_mu(kayit: str, parola: str) -> bool:
    if not ayar_makul(kayit):
        return False
    dongu = asyncio.get_running_loop()
    try:
        return await dongu.run_in_executor(HASH_HAVUZU, ph.verify, kayit, parola)
    except (VerificationError, InvalidHashError):
        return False


async def ana():
    kayit = ph.hash("Kadıköy-2024")
    print(await asyncio.gather(parola_dogru_mu(kayit, "Kadıköy-2024"),
                               parola_dogru_mu(kayit, "kadıköy-2024"),
                               parola_dogru_mu("bozuk-kayit", "Kadıköy-2024"),
                               parola_dogru_mu(kayit.replace(",t=6,", ",t=600,"), "Kadıköy-2024")))

asyncio.run(ana())

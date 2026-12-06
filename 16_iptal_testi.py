# iptal edilen istek, iş parçacığındaki hash bitmeden sınırı boşaltıyor mu?
import asyncio, threading, time
from concurrent.futures import ThreadPoolExecutor

calisan = 0; tepe = 0; kilit = threading.Lock()
def agir_is():
    global calisan, tepe
    with kilit:
        calisan += 1; tepe = max(tepe, calisan)
    time.sleep(0.3)
    with kilit:
        calisan -= 1

async def semafor_ile(sinir):
    async with sinir:
        await asyncio.to_thread(agir_is)

async def havuz_ile(havuz):
    await asyncio.get_running_loop().run_in_executor(havuz, agir_is)

async def dene(ad, yap):
    global tepe; tepe = 0
    gorevler = [asyncio.create_task(yap()) for _ in range(4)]
    await asyncio.sleep(0.05)
    gorevler[0].cancel()          # ilk istemci bağlantıyı koparmış gibi
    await asyncio.gather(*gorevler, return_exceptions=True)
    await asyncio.sleep(0.4)
    print(f"{ad}: aynı anda çalışan en fazla iş = {tepe} (sınır 1)")

async def ana():
    sinir = asyncio.Semaphore(1)
    await dene("Semaphore(1) + to_thread", lambda: semafor_ile(sinir))
    havuz = ThreadPoolExecutor(max_workers=1)
    await dene("ThreadPoolExecutor(max_workers=1)", lambda: havuz_ile(havuz))
asyncio.run(ana())

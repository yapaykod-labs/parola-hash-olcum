"""Aynı anda gelen 64 giriş isteği: sınırsız asyncio.to_thread ile Semaphore ile sınırlanmış hali.
Her mod ayrı bir süreçte çalışır ki tepe bellek ölçümü birbirine karışmasın."""
import asyncio
import os
import statistics
import subprocess
import sys
import threading
import time

import psutil
from argon2 import PasswordHasher

ISTEK = 64
ph = PasswordHasher(time_cost=6, memory_cost=128 * 1024, parallelism=1)


def calistir(sinir: int) -> None:
    surec = psutil.Process()
    kayit = ph.hash("dogru-parola")
    taban = surec.memory_info().rss
    tepe = [taban]
    bitti = threading.Event()

    def izle():
        while not bitti.is_set():
            tepe[0] = max(tepe[0], surec.memory_info().rss)
            time.sleep(0.002)

    threading.Thread(target=izle, daemon=True).start()
    kilit = asyncio.Semaphore(sinir) if sinir else None

    async def giris():
        t0 = time.perf_counter()
        if kilit:
            async with kilit:
                await asyncio.to_thread(ph.verify, kayit, "dogru-parola")
        else:
            await asyncio.to_thread(ph.verify, kayit, "dogru-parola")
        return time.perf_counter() - t0

    async def ana():
        return await asyncio.gather(*(giris() for _ in range(ISTEK)))

    bas = time.perf_counter()
    sureler = sorted(asyncio.run(ana()))
    toplam = time.perf_counter() - bas
    bitti.set()
    yuzde = lambda p: sureler[min(len(sureler) - 1, int(p / 100 * len(sureler)))] * 1000
    ad = f"Semaphore({sinir})" if sinir else "sınırsız to_thread"
    print(f"{ad:<20} toplam {toplam:5.2f} s  saniyede {ISTEK / toplam:5.1f} doğrulama  "
          f"bekleme p50 {statistics.median(sureler) * 1000:6.0f} ms  p95 {yuzde(95):6.0f} ms  "
          f"p99 {yuzde(99):6.0f} ms  ek bellek tepe {(tepe[0] - taban) / 2**20:6.0f} MiB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        calistir(int(sys.argv[1]))
    else:
        print(f"{ISTEK} eş zamanlı giriş, Argon2id m=128 MiB t=6 p=1, os.cpu_count()={os.cpu_count()}, "
              f"varsayılan iş parçacığı havuzu={min(32, (os.cpu_count() or 1) + 4)}", flush=True)
        tek = ph.hash("x")
        t0 = time.perf_counter(); ph.verify(tek, "x"); print(f"tek doğrulama, boş makinede: {(time.perf_counter() - t0) * 1000:.0f} ms", flush=True)
        for s in (0, 16, 8, 4):
            subprocess.run([sys.executable, __file__, str(s)], check=True)

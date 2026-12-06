# Parola hash ölçümleri (YapayKod Labs #002)

MD5, SHA-256, PBKDF2, bcrypt, scrypt ve Argon2id'nin aynı bilgisayardaki hızı; Argon2id ayarı, paralellik ve eş zamanlı girişte bellek tüketimi; bcrypt'in 72 bayt sınırı, Unicode normalizasyonu, biber ve eski MD5 tablosundan göç örnekleri. Ölçümlerin anlatımı ve yorumları YapayKod'daki makalede:
Makale: https://yapaykod.com/t/76

Bu depo, makaledeki her sayıyı ve her kod çıktısını kendi bilgisayarında yeniden üretebilmen için var.

## Sonuçlar

Tek çağrı süresi (`02_hiz_karsilastirma.py`, her yöntem 2 saniye boyunca tekrarlanıp ortalaması alındı):

| Yöntem | Bir hash | Saniyede tahmin (tek çekirdek) |
|---|---|---|
| MD5 | 0,0005 ms | yaklaşık 2,2 milyon |
| SHA-256 (tuzlu) | 0,0005 ms | yaklaşık 2,2 milyon |
| PBKDF2-SHA256, 600.000 tur | ~148 ms | 7 |
| bcrypt, cost 12 | ~156 ms | 6 |
| scrypt, N=2^17 r=8 p=1 | ~289 ms | 3 |
| Argon2id, 19 MiB t=2 p=1 | ~13 ms | 78 |

Her yöntemin 30 ayrı ölçümü, medyanı ve p95 değeri: `sonuclar/ham_sonuclar.csv` ve `sonuclar/ham_sonuclar.json` (`ham_sonuclar.py` üretir).

64 eş zamanlı giriş, Argon2id 128 MiB t=6 p=1 (`07_eszamanli_giris.py`):

| Yöntem | Saniyede doğrulama | Bekleme p95 | Ek bellek tepe |
|---|---|---|---|
| Sınırsız `asyncio.to_thread` | 15,4–19,1 | 3,3–4,1 s | 4098 MiB |
| `Semaphore(16)` | 18,4–19,4 | 3,3–3,4 s | 2049 MiB |
| `Semaphore(8)` | 15,1–15,2 | 4,2 s | 1025 MiB |
| `Semaphore(4)` | 10,7–10,8 | 5,9 s | 513 MiB |

Aralıklar üç çalıştırmadan (`sonuclar/07_*.txt`). "Sınırsız" sürüm, asyncio'nun varsayılan havuzu (`min(32, çekirdek + 4)`) yüzünden 32 iş parçacığında kaldı: 32 × 128 MiB = 4 GiB.

## Dosyalar

| Betik | Ne yapar |
|---|---|
| `01_tuz.py` | Tuzsuz hash'te aynı parolanın aynı özeti, tuzla farklı özetler |
| `02_hiz_karsilastirma.py` | Altı yöntemin tek çağrı süresi |
| `03_pbkdf2_kayit.py` | PBKDF2 kaydı üretme, doğrulama; bozuk, boş ve aşırı tur sayılı kayıtları reddetme |
| `04_argon2_bcrypt_ornek.py` | argon2-cffi ve bcrypt ile temel kullanım |
| `05_argon2_ayar.py` | Üç bellek düzeyinde ~250 ms hedefine ulaşan tur sayısı (7 denemenin medyanı; sınıra yakın ayarlarda çalıştırmalar arasında bir tur oynayabilir) |
| `06_paralellik.py` | Aynı ayarda p=1 ile p=4 süre farkı |
| `07_eszamanli_giris.py` | 64 eş zamanlı doğrulama, sınırsız ve Semaphore'lu; her yöntem ayrı süreçte, bellek tepesi psutil ile |
| `08_sinirli_dogrulama.py` | Makaledeki async doğrulama örneği: ayrı iş parçacığı havuzu (16) ve kayıttaki Argon2 ayarlarına üst sınır |
| `09_bcrypt_72_bayt.py` | Türkçe karakterli 72 karakterlik parolanın 144 bayt tutması ve bcrypt 5'in hatası |
| `10_biber.py` | HMAC ile biber ve bcrypt; en az 32 baytlık `PAROLA_BIBERI` ister, bozuk ya da aşırı maliyetli kaydı reddeder |
| `11_unicode_nfc.py` | Aynı görünen iki parolanın NFC olmadan reddedilmesi |
| `12_md5_goc.py` | Tuzsuz MD5 tablosunu Argon2id ile sarmalayıp girişte yeniden hash'leme: koşullu UPDATE, yeniden çalıştırılabilir 1. adım, göç sürerken düz MD5'le giriş, kayıttaki Argon2 ayarlarına üst sınır |
| `13_goc_yaris.py` | Göç sırasında parola değişirse koşulsuz UPDATE'in yeni parolayı kaybetmesi |
| `14_goc_iki_kez_eski_kod.py` | Göçün ilk sürümü: 1. adım iki kez çalışınca kullanıcının kilitlenmesi |
| `15_argon2_ayar_kontrolsuz.py` | Tur sayısı 300'e çıkarılmış bir kaydın ayar kontrolü olmadan doğrulanma süresi |
| `16_iptal_testi.py` | İstek iptal edilince `Semaphore` + `to_thread` sınırının aşılması, iş parçacığı havuzunun aşılmaması |
| `ham_sonuclar.py` | `02`'deki ölçümün tek tek örnekleri, CSV ve JSON |

## Çalıştırma

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python 02_hiz_karsilastirma.py
python 07_eszamanli_giris.py      # yaklaşık 4 GiB boş bellek ister
python ham_sonuclar.py
# biber örneği:
#   Linux/macOS: PAROLA_BIBERI=$(python -c "import secrets;print(secrets.token_hex(32))") python 10_biber.py
#   PowerShell : $env:PAROLA_BIBERI = python -c "import secrets;print(secrets.token_hex(32))"; python 10_biber.py
```

Diğer betikler argümansız çalışır. `sonuclar/` klasöründeki `.txt` dosyaları bizim çalıştırmamızın çıktıları. Tuzlar ve özetler her çalıştırmada rastgele değişir; süreler donanımına göre değişir.

## Ölçüm ortamı

- AMD Ryzen 9 7950X (16 fiziksel, 32 mantıksal çekirdek), 32 GB RAM, Windows 11
- Python 3.12.10, OpenSSL 3.0.16
- argon2-cffi 25.1.0, argon2-cffi-bindings 26.2.0, bcrypt 5.1.0, psutil 7.1.3

## Sınırlar

- Süreler tek bir masaüstü işlemcide, tek çekirdekte ölçüldü. Saldırganın ekran kartı ya da özel donanımdaki hızı ölçülmedi; bu tablodaki "saniyede tahmin" savunma tarafındaki maliyeti gösterir, saldırı hızını değil.
- Hash üretme ve doğrulama ayrı ayrı ölçülmedi; ikisi aynı hesabı yaptığı için süreleri çok yakındır.
- Eş zamanlılık ölçümü tek süreçli bir asyncio programında yapıldı. Birden fazla işçi süreci çalıştıran bir sunucuda toplam bellek, işçi sayısı × sınır × bellek ayarı olur.
- Bellek tepesi süreç RSS'inin 2 ms aralıklarla örneklenmesiyle ölçüldü; çok kısa sıçramalar kaçabilir.

## Lisans

Kod MIT lisansı ile paylaşılıyor (`LICENSE`). Kaynak gösterirsen seviniriz.

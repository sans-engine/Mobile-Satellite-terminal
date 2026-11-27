# Kısa not: Furkan Cebecioğlu, 27 Kasım 2026

**Kayıt:** `uart_kayit.txt` yapıştırılan metinden dosyaya yazıldı (311 satır). Hasan'ın orijinal dosyası elindeyse aynı komutlar onun üzerinde de çalıştırılmalı. Orijinal dosya hiçbir aşamada değiştirilmedi (SHA-256 öncesi/sonrası aynı).

## Sayılar (gerçek kayıt)
| | Sonuç |
|---|---|
| Toplam satır (boş hariç) | 311 |
| Geçerli | 310 (309 `T=<ms>;SAY=<n>` + 1 `BASLADI`) |
| Bozuk | 1 |
| Boş satır | 0 |
| Süreklilik farkı | Kesim 1: 0 ms, kesim 2: 0 ms (kesim bazlı en büyük fark: 0 ms, sınır 2000 ms) |
| `SAY` atlaması | 0 |
| PING / PONG | 0 / 0: **denenmedi**, kayıtta PING/PONG satırı yok |
| Bozuk-3 kopyasında bozuk sayacı | 1 → 4 (tam +3) |

## Bozuk satır (silinmedi)
- Satır 311: `T`. Neden: tek başına `T`, yarım (kesik) satır. Kaydın sonu satır ortasında bitmiş ya da yapıştırma kesilmiş olabilir; hangisi olduğu kayıttan anlaşılmıyor.

## Kayıttan çıkanlar
- Kayıt kartın 344. saniyesinde başlıyor (`SAY=344`), `SAY=385`'ten sonra `BASLADI` geliyor ve sayaç 1'e dönüyor: kart bir kez yeniden başlamış. Nedeni kayıttan anlaşılmıyor.
- Şartnamedeki süreklilik kuralı tüm dosyaya tek parça uygulanırsa 385000 ms çıkar. Bu yeniden başlatma yüzündendir, satır kaybı değildir. Bu yüzden arayüz kaydı `BASLADI` ya da `T` geri gitmesinde **kesimlere** böler ve kuralı her kesimde ayrı uygular. Kesim içinde kayıp olursa yine yakalanır (testli).
- Kesim 1: 42 satır (T 344000..385000). Kesim 2: 267 satır (T 1000..267000). İkisinde de satır atlaması yok.

## Dosyalar
`ekran1_orijinal.png` (toplam/geçerli/bozuk/süreklilik), `uart_kayit_bozuk3.txt` (eklenen 3 bozuk satır: `T=12x4;SAY=5` satır 78, `SAY=7` satır 157, 120 karakterlik satır 236), `ekran2_bozuk3.png`, `uart_protokol_v0.md`, `protocol.py`, `test_protocol.py`, `test_cikti.txt` (76/76 geçti).

`ORNEK_ekran_gosterim.png` uydurma örnek dosyadan alındı, donanım kanıtı değildir.

## Sonraya kalan
- Tek satır biçimine geçiş kararı (v0 `BOOT`/`CNT` ya da `BASLADI`/`T=;SAY=`): kaptan, PING/PONG sonrası.
- PING/PONG kaydı gelince arayüzde açılıp Hasan'ın "10 PING → x PONG" sonucuyla karşılaştırılacak.
- 10 komut testi tablosu (v0 Bölüm 7): kartta komut ayrıştırıcı yazılınca.

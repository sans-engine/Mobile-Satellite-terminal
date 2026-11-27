# UART protokolü v0 (düzeltilmiş, 27 Kasım 2026)

Hazırlayan: Furkan Cebecioğlu. Durum: taslak. Kart tarafı bugün bu belgeye göre değil, **geçici F407 biçimine** (Bölüm 9) göre çalışıyor. Arayüz ikisini de tanır.

## 1. Amaç
Kart ile bilgisayar arasında satır satır okunabilen, bozuk satırı fark edilebilen bir metin biçimi.

## 2. Fiziksel katman
- Bağlantı yolu: Hasan'ın kayıt dosyasının ilk satırından alınacak (USB CDC ya da USB-TTL). Hasan'ın notu gelmeden doldurulmaz.
- Baud, pinler ve gerilim seviyesi: aynı nottan alınacak. Henüz yazılmadı.

## 3. Satır kuralları
- ASCII karakterler (32–126). Türkçe karakter yok (`BASLADI`, `BAŞLADI` değil).
- Satır sonu `\n` (`\r\n` de kabul). En fazla 100 karakter.
- Alanlar virgülle ayrılır, ondalık ayracı nokta. Zaman (`ms`) ve sayaç: ondalıksız, 0..4294967295.
- Boş satır hata sayılmaz, ayrıca sayılır.

## 4. Sağlama toplamı (isteğe bağlı)
Satırın sonuna `*HH` eklenebilir. `HH`, `*` işaretinden önceki tüm karakterlerin XOR'unun iki haneli büyük harf onaltılık yazımıdır. Sağlama varsa tutmak zorundadır, tutmazsa satır bozuktur. Yoksa satır "denetimsiz" olarak kabul edilir. Geçici F407 biçiminde sağlama yoktur.

## 5. Karttan bilgisayara (v0)
| Satır | Anlamı |
|---|---|
| `BOOT,<fw>,<ms>` | Açılışta 1 kez |
| `CNT,<ms>,<n>` | Sayaç |
| `PONG` | `PING`'e yanıt |
| `OK` | Geçerli komut kabul edildi |
| `ERR,<KOD>` | Geçersiz komut (`UNKNOWN`, `ARGS`, `RANGE`) |
| `T,<ms>,<mod>,<durum>,<komut_az>,<komut_el>,<gerçek_az>,<gerçek_el>,<roll>,<pitch>,<yaw>,<hata>,<bayrak_hex>` | Telemetri (13 alan). `T,` ile `T=` karışmaz. |

## 6. Bilgisayardan karta
`PING`, `MODE,<MAN|TGT|SAT>`, `AZEL,<az>,<el>`, `SAT,<4B|5A>`, `SITE,<enlem>,<boylam>,<yükseklik>,<ofset>`, `START`, `STOP`. Büyük/küçük harf duyarlı.

## 7. Komut testleri (10 komut)
Kartta komut ayrıştırıcı yazılınca doldurulacak. Aşağıdaki beklenen yanıtlar öneridir.

| # | Komut | Beklenen yanıt | Kart sonucu |
|---|---|---|---|
| 1 | `PING` | `PONG` | denenmedi |
| 2 | `MODE,SAT` | `OK` | denenmedi |
| 3 | `SITE,36.90,30.70,30,0.0` | `OK` | denenmedi |
| 4 | `START` | `OK` | denenmedi |
| 5 | `STOP` | `OK` | denenmedi |
| 6 | `XYZ` | `ERR,UNKNOWN` | denenmedi |
| 7 | `ping` | `ERR,UNKNOWN` | denenmedi |
| 8 | `MODE` | `ERR,ARGS` | denenmedi |
| 9 | `SITE,abc` | `ERR,ARGS` | denenmedi |
| 10 | `AZEL,10,95` | `ERR,RANGE` | denenmedi |

## 8. Örnek satırlar
Sağlamalar Python ile hesaplandı ve `test_protocol.py` her çalıştığında bu bloklardaki satırları denetler.

Geçerli:
```uart-gecerli
BOOT,F407TEST,12*76
CNT,100,1*59
CNT,200,2
PONG*16
OK*04
ERR,UNKNOWN*21
T,1250,SAT,TRACK,149.70,42.60,149.75,42.55,4.80,-3.10,2.00,0.07,0*4E
T,1250,SAT,TRACK,149.70,42.60,149.75,42.55,4.80,-3.10,2.00,0.07,0
BASLADI
T=1000;SAY=1
PONG;T=1234
PING
```

Bozuk:
```uart-bozuk
CNT,abc,1
CNT,100,1*00
T=abc;SAY=5
T=1000
SAY=3
T=12x4;SAY=5
```

## 9. Geçici F407 biçimi (27.11)
| Satır | Anlamı |
|---|---|
| `BASLADI` | Açılışta 1 kez |
| `T=<ms>;SAY=<n>` | Saniyede 1 |
| `PONG;T=<ms>` | Gelen `PING`'e yanıt |
| `PING` | Bilgisayardan giden (terminal yankısı olarak kayıtta görünebilir) |

Bu biçim v0'daki `BOOT` / `CNT` biçiminden farklıdır. Yarın kart tarafı değiştirilmez, arayüz bu biçime uyar. Tek biçime geçiş, PING/PONG çalıştıktan sonra kaptanın kararıyla yapılır.

## 10. Arayüzün satır kuralları
- Geçerli satır: bilinen tür, doğru alan sayısı, sayılar sayı, (varsa) sağlama doğru, ASCII, en fazla 100 karakter.
- Bunların dışındaki her boş olmayan satır **bozuk** sayılır. Sayaç artar, satır silinmez, nedeni listelenir.
- Süreklilik: `son T − ilk T` ile `(geçerli T satırı − 1) × 1000 ms` arasındaki fark. 2000 ms'den büyükse "satır kaçıyor olabilir". `T=<ms>;SAY=<n>` satırlarına uygulanır, en az 2 geçerli satır gerekir, yoksa "ölçülmedi". Kart yeniden başlarsa (`BASLADI` görülürse ya da `T` geriye giderse) kayıt kesimlere bölünür, kural her kesimde ayrı uygulanır ve en büyük fark gösterilir. Kural tüm dosyaya tek parça uygulanırsa yeniden başlatma yüzünden yanıltıcı büyük bir fark çıkar.
- Ayrıca gösterilir: toplam, geçerli, bozuk, boş, PING ve PONG sayısı, `SAY` atlaması.
- Kayıt dosyası hiçbir zaman değiştirilmez. Dosyadan okunan veri canlı bağlantı gibi gösterilmez.
- Adı `ORNEK` ile başlayan dosyalar donanım kanıtı değildir ve ekranda öyle işaretlenir.

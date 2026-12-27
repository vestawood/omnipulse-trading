# Strateji v3 — Kullanım Kılavuzu (Türkçe)

**Dosya:** `d:\2- clime-uygulamalari\fibabanka\MD FILES\kullanim_kilavuzu_v3.md`  
**Amaç:** FibaBanka BIST 100 günlük tarama ve Telegram uyarıları için Strateji v3'nin pratik kullanım kılavuzu.  
**Durum:** Uygulandı (`analiz.py`, `aday.py`, `uyari.py`, `app.py`); `portfoy.json`'ye el ile yazım gerekir.

---

## 1. Strateji v3 Kuralları (Özet)

| Adım | Kural | Açıklama |
|------|-------|----------|
| 1 | **Piyasa Rejimi** | XU100 (BIST 100) kapanışı EMA50 üstünde **2 ardışık gün** (histerez) |
| 2 | **Giriş Sinyali** | Hisse kapanışı > EMA50 **VE** EMA12 > EMA50 **VE** 40 ≤ RSI ≤ 75 **VE** RVOL ≥ 1.2 |
| 3 | **İlk Stop** | Giriş fiyatı − 1,5 × ATR14 |
| 4 | **Giriş Fiyatı** | Ertesi gün açılış (Yahoo ~15 dk gecikmeli, Fiba ekranında onaylayın) |
| 5 | **Lot Hesabı** | Kasanın %1'i risk, stop mesafesine bölünür |
| 6 | **Çıkış — Kısmi** | Fiyat giriş + 2,0 × R'ye ulaştığında **%50 satılır**, kalan stop **maliyet (breakeven)**'e çekilir |
| 7 | **Çıkış — Kalma** | Kalan %50: kapanış < EMA25 olduğunda tamamen çıkar |
| 8 | **Çıkış — Zaman** | 20 işlem günü açık ve +1R'ye ulaşılmadıysa kapanışta çıkar |
| 9 | **Gap Riski** | Açılış fiyatı stop'un altındaysa, açılış fiyatında çıkar (gerçekçi kayma) |

## 2. Günlük BIST 100 Taramasını Çalıştırmak

### Zaman
En iyi saat: **18:15'den sonra** (BIST kapanışı 17:55, Yahoo veri ~15 dk gecikmeli, son mum tamalanmış olur).

### Yöntem A — Web Arayüzü (`app.py`)
1. `app.py`'yi çalıştırın (`streamlit run app.py`).
2. Sağ üstteki sekmelerden **🎯 v3 Tarama** sekmesine girin.
3. "Taranacak Hisseler" listesinden BIST 100'ü seçin (varsayılan hepsi seçili).
4. **"🚀 v3 Tarama Başlat (BIST 100)"** düğmesine basın.
5. 1–3 dakika içinde sonuçlar çıkar. AL adayı olan hisseler tablo olarak gösterilir.

### Yöntem B — Telegram Botu (`uyari.py`)
Telegram botunuza şu komutu gönderin:

```
/v3tarama
```

Bot, BIST 100'ü tarar ve AL adaylarını şu biçimde iletir:

```
🟢 v3 AL ADAYLARI (27.12.2026 18:35)
Tarama: 100 hisse, 3 sinyal, 0.25% komisyon göz önünde bulunduruldu.

ASELS: giriş≈353.25 TL, stop≈348.50 TL (1.5×ATR14=2.30), lot≈43, risk≈206 TL, RSI=62.0, RVOL=1.45
TUPRS: giriş≈348.50 TL, stop≈342.00 TL (1.5×ATR14=3.20), lot≈31, risk≈201 TL, RSI=58.0, RVOL=1.62
...

⚠️ Bu bir otomatik giriş değildir. Portföye eklemek için FibaBanka terminalinde manuel işlem yapın.
```



## 3. Almış Olduğunuz Hisseyi Sisteme Kaydetmek

FibaBanka terminalinde v3 sinyaline uygun bir hisseye alış yaptıktan sonra, `app.py`'daki **🎯 v3 Tarama** sekmesindeki **"📥 v3 Pozisyon Kaydı"** bölümünü kullanın:

| Alan | Ne Yazmalı |
|------|------------|
| Hisse kodu | Örn. ASELS, TUPRS |
| Yön | **AL** (varsayılan) |
| Lot | Terminaldeki alış lotu |
| Fiyat | Gerçek alış fiyatınız (örn. 353,25) |
| Tarih | Alış tarihi (bugün) |
| Komisyon | Aracı kurumunuzdaki tek yön komisyon % (vars. 0.05) |
| Stop | v3 stopu: Giriş − 1,5 × ATR14 (örn. 348,50) |
| ATR14 | Günlük ATR14 değeri (örn. 2,30) |

**"Kaydet (v3 stratejisi olarak)"** düğmesine basın. Pozisyon `portfoy.json`'a `"strategy": "v3"` alanıyla yazılır.

> ⚠️ **Önemli:** Tarama yalnızca sinyal verir, otomatik alış yapmaz. Giriş kararı ve gerçek alış işlemi sizin FibaBanka terminalinizdedir. Bu adımı atlatırsanız sistem pozisyonunuzu izleyemez.


## 4. Telegram Uyarıları ve Ne Yapmalı

`uyari.py`'daki `v3_pozisyon_kontrol` fonksiyonu, açık v3 pozisyonlarını her kontrol turunda izler ve şu uyarıları gönderir:

### 🔔 +2R KISMI ÇIKIŞ
```
🔔 v3 +2R KISMI ÇIKIŞ: ASELS %50 satış @ 365.00 TL (R=+2.00), kalan stop → maliyet (353.25)
```
**Ne yapmalı:** Fiba terminalinde **%50 lotu satın**, kalan lotun stop'unu **alış fiyatına (maliyet)** çekin. Uygulamada Portföy → Stop alanını da güncelleyin.

### 🔴 v3 ÇIKIŞ (stop / gap_stop / ema25_trail / time_stop)
```
🔴 v3 ÇIKIŞ (stop): ASELS 43 lot @ 348.50 TL (R=-1.50)
🔴 v3 ÇIKIŞ (ema25_trail): ASELS 22 lot @ 345.00 TL (R=-0.80)
🔴 v3 ÇIKIŞ (gap_stop): TUPRS 31 lot @ 330.00 TL (R=-2.00)
⏰ v3 ÇIKIŞ (time_stop): ASELS 22 lot @ 350.00 TL (R=-0.10)
```
**Ne yapmalı:** Fiba terminalinde **kalan lotu tamamen satın**. Pozisyonu kapattıktan sonra uygulamada Portföy → İşlem geçmişinden SAT kaydı ekleyin (veya `portfoy.json`'ı elle düzenleyin).


## 5. `portfoy.json` İçindeki v3 Pozisyon Biçimi

Kaydedilen bir v3 AL işlemi şöyle görünür:

```json
{
  "id": 25,
  "tarih": "2026-12-24",
  "kod": "ASELS",
  "yon": "AL",
  "lot": 43,
  "fiyat": 353.25,
  "komisyon": 0.0005,
  "strategy": "v3",
  "entry": 353.25,
  "stop": 348.50,
  "atr": 2.30,
  "risk": 4.75,
  "reached_1r": false,
  "partial_exited": false,
  "days_held": 0
}
```

+2R kısmi çıkış sonrası:
- `"partial_exited": true` olur
- `"breakeven_stop": 353.25` eklenir
- `"kalan_lot": 22` (örnek) yazılır

Tam çıkış sonrası `portfoy.json`'a bir SAT işlemi eklenir ve `hedefler[kod]["v3_state"] = "closed"` olarak işaretlenir.

---

## 6. Günlük İş Akışı (Önerilen)

| Zaman | İşlem | Araç |
|-------|-------|------|
| 17:55 | BIST kapanışı | Fiba terminali |
| 18:15–18:30 | `app.py` → 🎯 v3 Tarama sekmesi → "v3 Tarama Başlat" | Web arayüzü |
| 18:30+ | AL adayı varsa, Fiba terminalinde manuel alış yapın | Fiba terminali |
| Alış sonrası | `app.py` → 🎯 v3 Tarama → "v3 Pozisyon Kaydı" → kaydet | Web arayüzü |
| Her gün (otomatik) | `uyari.py` kontrol turu: +2R, EMA25, stop, zaman uyarıları | Telegram |
| Çıkış sinyali geldiğinde | Fiba terminalinde satış yapın, uygulamada SAT kaydı ekleyin | Fiba + uygulama |

---

## 7. Önemli Uyarılar

1. **Yahoo verisi ~15 dk gecikmelidir.** Gerçek kararda mutlaka FibaBanka ekranındaki canlı fiyatı onaylayın.
2. **Sistem yatırım tavsiyesi değildir.** Kural tabanlı bir ön tarama aracıdır.
3. **portfoy.json'a elle yazım yaparken dikkatli olun.** Yanlış bir veri, kalan pozisyon hesaplarını bozabilir. Yedek olarak `portfoy_backup.json` saklanmıştır.
4. **Komisyon ve kayma hesabında %0,25 round-trip varsayılmıştır.** Aracı kurumunuzun ücreti farklıysa `uyari_ayar.json` veya `app.py` kenar çubuğundan güncelleyin.
5. **Gap riski:** BIST'te gece sera fiyatı açılışta stopun altında açılabilir. Bu durumda açılış fiyatında çıkar (gerçekçi kayma kabul edilir).

---

## 8. Sorun Giderme

| Sorun | Çözüm |
|-------|-------|
| Tarama sonucu yok | Piyasa rejimi zayıf olabilir (XU100 EMA50 altı) veya filtreler çok sıkı. `uyari_ayar.json` üzerinden RSI/RVOL eşiklerini yumuşatabilirsiniz. |
| Telegram'a mesaj gelmiyor | `telegram_ayar.json`'da token ve chat_id'nin doğru olduğundan emin olun; bota `/start` yazın. |
| v3 pozisyonu izlenmiyor | `portfoy.json`'daki ilgili AL işleminin `"strategy": "v3"` alanı olduğundan emin olun. |
| Stop/hedef güncellenmiyor | `app.py` Portföy sekmesinde "Stop / hedef güncelle" formunu kullanın veya `portfoy.json`'u elle düzenleyin. |

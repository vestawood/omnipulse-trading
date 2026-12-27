# BIST ORB Paneli: Proje Durumu

**Sürüm: v1.35** · **Doküman: proje_durum.md v1.35** (`app.py` içindeki `APP_SURUM`, `uyari.py`/`aday.py` başlık satırı ve bu doküman aynı numarayı taşır; arayüzde başlığın altında "Sürüm v1.35" yazar (bir-nokta-otuz-bir; v1.3 ile karıştırmayın))
Son güncelleme: 24.12.2026 (v1.35: **kenar çubuğunda elle kod ekleme formu**; v1.34: **altın/gümüş takibi** (XAUUSD, XAGUSD, XAUTRYG, XAGTRYG); v1.33: **SMA200 altı "ÇIK" kuralı yükselen hissede kaldırıldı** (yalnızca fiyat SMA50 altındaysa ve toparlanmıyorsa çıkış); v1.32: **yükselen hissede "yarısını sat" hatası düzeltildi** (düşüş kanıtı azaltması fiyat toparlanırken ertelenir, aşırı uzama %25→%35); v1.31: **gösterge paneli anlık kayıt** (form kaldırıldı, renk/kutu/sayı değişince hemen yazılır); v1.30: Bollinger bant aralığı zemin rengi ve opaklığı ayarı; v1.29: Bollinger orta çizgisi tam sarı ve 2 px; v1.28: kart/özet sayıları Türkçe biçimde (1.976 TL); v1.27: orta/uzun vade **düşüş trendi kanıt skoru** (günlük+haftalık, 9 kriter) eklendi; v1.26: **orta/uzun vade pozisyon kararı** (varsayılan) ve Plan sekmesine **15 dakikalık** grafik; v1.25: günlük veri süresine **6 ay** eklendi, açılış 6 ay; v1.24: trend aracı **sonsuz döngü hatası** düzeltildi, silme düğmeleri güçlendirildi, Delete tuşu; v1.23: 1/2/3 yıl seçimi gerçekten çalışır (grafik 150 mumla sınırlıydı); v1.22: günlük grafikte **1/2/3 yıl** veri süresi seçimi (varsayılan 2 yıl); v1.21: düşey imlecin **tepesinde** tarih/saat etiketi; v1.20: grafik üstündeki OHLC satırının başına imlecin tarih/saati eklendi; v1.19: trend çizgisi **ikinci tıklama/kayıt akışı sağlamlaştırıldı**, araç çubuğunda canlı **Kayıt durumu** göstergesi; v1.18: **trend çizgileri sunucu dosyasına (`trend_cizgileri.json`) kaydedilir**, hisse değişince kaybolmaz; v1.17: gösterge panelinde **Tümünü kapat/aç**, **Varsayılan** kutuları her zaman geri getirir, trend çizgisi kaydı çoklu depolamaya alındı; v1.16: trend çizgisi düzeltmeleri: ince çizgi, gelecek bölgeye uzatma, listeden seçme, açık silme onayı; v1.15: grafikte tıklayarak çizilen **trend çizgisi** aracı (tarayıcıda kayıtlı); v1.14: gösterge ayar sistemi (`gosterge_ayar.json`: uzunluk, renk, tek tek aç/kapat), SMA14/SMA50 çizgileri, EMA50 aynen kaldı; v1.13: aday süzgecine asgari kazanç/risk ≥ 1,2 filtresi, harici yapay zekâ önerilerinin değerlendirmesi, devir teslim bölümü; v1.12: gün içi uyarılar (EMA50 altı çıkış, elde tutulan hisseler için ORB giriş/stop), Portföy "Stop" sütunu "Günlük stop" oldu; v1.11: Portföy tablosunda Türkçe sayı biçimi ve alış fiyatları/alış maliyeti sütunları; v1.10: Portföy tablosuna Maliyet (TL) sütunu; v1.9: Portföy tablosunda kâr/zarar renkleri ve günlük değişim okları; v1.8: günlük portföy özeti, iz süren stop bildirimi, işlem saati, v1.7'deki `aday_saati` hatasının düzeltmesi; v1.7: aday taraması her hafta içi kapanıştan sonra kendiliğinden Telegram'a gelir; v1.6: aday taramasına elde tutulan hisseler de dahil edildi, aday çıkarsa "ekleme" önerisi/uyarısı gösterilir; v1.5: BIST 100 aday taraması)

Sürüm numaralandırması v1.0 ile başladı. Önceki sürümler numarasızdı; aşağıda "Önceki sürüm" başlıklarıyla duruyor. **Kural (kullanıcı isteği, 28.11.2026'da yinelendi):** (1) her yeni sürüm numara alır ve her sürümle birlikte bu dosya da teslim edilir; (2) bu dosya da sürüm numarası taşır (üstteki "Doküman: proje_durum.md vX.Y" satırı) ve numaralar birlikte artırılır: `APP_SURUM`, kod dosyalarının başlık satırı (`uyari.py`, `aday.py`) ve bu doküman. Kod değişmese bile bir çalışma teslim ediliyorsa numara alır (v1.4 sonrası akşam çalışması numarasız kalmıştı; bu yüzden v1.5'e dahil edildi). Hata düzeltmesi/küçük değişiklik: v1.7, v1.8...; büyük özellik: v2.0. Önceden planlanan işler (alım saati, günlük özet, iz süren stop) v1.8'de yapıldı (v1.7 otomatik aday taramasına ayrılmıştı).

## Sürüm geçmişi

| Sürüm | Tarih | Özet |
| --- | --- | --- |
| v1.35 | 24.12.2026 | Kenar çubuğundaki "Listede olmayan hisse ekle" kutusu (`accept_new_options`) yazılan kodu kabul etmiyordu. Altına `st.form` içinde düz metin kutusu + ➕ Ekle düğmesi eklendi (`_kodlari_ekle`, virgülle çok kod, Enter çalışır, eklenen ilk kod seçilir); "Listeden Hisse Seçin" kutusuna `key="secili_hisse"` verildi. Denenmedi (derleniyor) |
| v1.34 | 24.12.2026 | **BIST dışı enstrüman:** tüm Yahoo çağrıları `KOD.IS` eklediği için XAUUSD/XAGUSD/XAUTRYG/XAGTRYG veri bulamıyordu. `analiz.py`'ye `EMTIA`, `emtia_mi`, `yahoo_gecmis(kod, period, interval, yf=None)` eklendi: XAUUSD→`XAUUSD=X` (olmazsa `GC=F`), XAGUSD→`XAGUSD=X` (olmazsa `SI=F`); ...TRYG = ons x `USDTRY=X` / 31,1035 (gram TL). `XAYTRYG` yazımı XAUTRYG'ye çevrilir (`kod_temizle`). `isy_gunluk` emtiada çağrılmaz; temel veri boş; ORB (5 dk) emtiada kapalı. `app.py` (veri_cek, veri_uzun, temel_al, Ekle düğmesi) ve `uyari.py` (gunluk_veri, araştırma, orb_veri) bu yardımcıyı kullanır. **Sahte Yahoo ile denendi; gerçek Yahoo verisiyle denenmedi.** BIST'e özgü kurallar (seans saatleri, BIST 100 karşılaştırması) emtiada anlamsız olabilir |
| v1.33 | 19.12.2026 | **ASELS 18.12'de alındı, ertesi gün "ÇIK: SMA200 altında iki kapanış" geldi** (fiyat 354,25, SMA50 339,91 üstünde, yükseliyor). `uzun_vade_karar`: SMA200 altı 2 kapanış çıkışı artık yalnızca **fiyat SMA50 altındaysa ve toparlanmıyorsa** tetiklenir; aksi halde TUT + "SMA200 altında, yükseliş teyit edilmedi, ilave yapmayın" notu. Sizin stop'unuz, izleyen stop, SMA50 altı + düşen ortalama kuralları aynı. Sentetik veriyle denendi, gerçek ASELS verisiyle denenmedi. `analiz.py`, `app.py` (sürüm); `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.32 | 19.12.2026 | **ASELS yükselirken "yarısını sat" uyarısı:** `uzun_vade_karar`'da düşüş kanıtı ≥3 (AZALT) ve ≥5 (ÇIK) kuralları gecikmeli göstergelerden (50/100 SMA, haftalık SMA/RSI, alçalan tepe-dip, endeksten zayıflık) geldiği için fiyat sert yükselirken de tetikleniyordu. Artık `toparlaniyor` (fiyat 20 günlük ortalamanın üstünde **ve** 5 gün önceki kapanıştan yüksek) iken bu iki kural atlanır, karar TUT olur ve not düşer. Fiyat bazlı kurallar (sizin stop'unuz, izleyen stop, SMA200 altı 2 kapanış, SMA50 altı + düşen ortalama) değişmedi. Aşırı uzama kâr al eşiği `UZUN_UZAMA = 35` (eskiden %25). Sentetik veriyle denendi (yükselen seride kanıt 4 iken TUT); **gerçek ASELS verisiyle ve `uyari.py` bende olmadığından Telegram mesajıyla denenmedi**. Dosyalar: `analiz.py`, `app.py` (sürüm); `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.31 | 19.12.2026 | **Gösterge paneli hatası:** renk (ve diğer) kutuları `st.form` içindeydi; form Kaydet'e basılana kadar değer göndermediği için renk seçince grafik değişmiyordu. Form kaldırıldı; her kutu/sayı/renk `on_change` ile **anında** `gosterge_ayar.json`'a yazılır (`_gst_uygula`), Kaydet düğmesi silindi; ↩️ Varsayılan, ☐ Tümünü kapat, ☑ Tümünü aç düğmeleri `_gst_toplu` ile çalışır (kutu anahtarları `gstver` ile yenilenir). Geçersiz değer (örn. kısa EMA ≥ uzun EMA) kaydedilmez, kırmızı hata çıkar. Sayı kutularında Enter gerekir. **Gerçek Streamlit'te denenmedi** (yalnızca derleniyor). Yalnızca `app.py` değişti; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.30 | 18.12.2026 | **Bollinger bant aralığı zemini:** Gösterge Ayarları → Bollinger'a **"Zemin (bant aralığı)" rengi** ve **"Zemin opaklığı %"** (0-100; **0 = boyama yok**; varsayılan `#3b82f6`, %10). `gosterge_ayar.json` anahtarları `renk_zemin`, `zemin`. Çizim: üst bant altı alan serisi (zemin rengi), alt bant altı zemin yerine beyaz alan serisiyle örtülür (Lightweight Charts'ta iki çizgi arası dolgu yok); alt bandın altında ızgara çizgileri örtüldüğü için kaybolur (açık gri, fark edilmez). Chromium ile görüntü doğrulandı. Grafik sabit beyaz zeminlidir; koyu tema eklenirse örtü rengi değişmeli. `analiz.py` (`grafik_verisi` → `bbzemin`), `app.py` (şablon + panel); `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.29 | 18.12.2026 | **Bollinger orta çizgisi:** kalınlık 1 → 2 px, varsayılan renk `#eab308` → **`#ffff00` (tam sarı)**. Kayıtlı `gosterge_ayar.json`'da eski varsayılan (`#eab308`) duruyorsa otomatik yeni renge çevrilir (`gosterge_dogrula`); başka renk seçtiysen dokunulmaz. `analiz.py`; `app.py`/`uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.28 | 18.12.2026 | Portföy kartları ve diğer özet sayılar (maliyet, değer, K/Z, kasa, BIST 100, stop'ta max kayıp, lot tutarı) **Türkçe biçime** çevrildi (binlik nokta, ondalık virgül; `app.py` → `tr_s(x, d, isaret)`). Portföy tablosu zaten doğruydu (kullanıcı kontrol etti; hesaplar yeniden doğrulandı), değişmedi. `app.py`; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.27 | 18.12.2026 | Kullanıcının başka bir yapay zekadan getirdiği "orta/uzun vadede düşüş trendi nasıl belirlenir" metninden **uygulanabilen kısımlar** `analiz.dusus_kanitlari(df, fiyat, endeks)` olarak eklendi (9 kriter, veri yetmeyen kriter sayılmaz): günlükte son 3 kapanış 50 **ve** 100 SMA altı; alçalan tepe+dip (5 mumluk swing); günlük RSI 5 gün <50; Death Cross (son 20 gün); haftalık kapanış < 50 haftalık SMA; haftalık RSI <50; 20h SMA 50h SMA'yı aşağı kesti (8 hafta); dağıtım (düşen haftada 1,5× ort. hacim); BIST 100'e göre 60 günde ≥10 puan zayıflık. `uzun_vade_karar`: **≥3 kanıt → yarısını azalt** (kalan için retest başarısızsa/izleyen stop kırılırsa kapat), **≥5 → çık**; ≥2 kanıtta ilave yapılmaz; kanıtlar açıklamaya yazılır (`dusus_skor`, `dusus_kanit`). `endeks` parametresi (BIST 100 günlük) `app.py` ve `uyari.py` çağrılarına bağlandı. **Uygulanmayanlar:** 200 haftalık SMA (≈4 yıl veri gerekir; veri 2 yıl), temel analiz (bilanço/sektör) ve aylık grafik; eşikler metinden alındı, **geriye dönük sınanmadı**. `analiz.py`, `app.py`, `uyari.py` |
| v1.26 | 18.12.2026 | **Yatırım ufku:** kullanıcı kısa vadeyle ilgilenmiyor, orta/uzun vade istiyor (ASELS'te "TAMAMEN ÇIK" verilmiş, birkaç gün sonra fiyat çıkış seviyesinin çok üstüne çıkmış ve 09.12.2026'da sert yükselmiş). Eski mantık stop'u **önceki 5 günün dibi** alıyor ve günlük SAT/aşırı alım sinyallerini çıkış sayıyor: orta/uzun vade için fazla dar. Yeni `analiz.uzun_vade_karar`: stop = **22 günün zirvesi − 4×ATR(14)** (izleyen), trend = **SMA50/SMA200**; çıkış: sizin stop'unuz, izleyen stop (kapanış bazlı), SMA200 altında 2 kapanış; azalt: SMA50 altında ve düşüyor, ağırlık aşımı; kısmen kâr al: SMA50'nin %25+ üstü, hedef; ilave: yükseliş trendinde SMA50'ye ≤%4 yakın geri çekilme; günlük SAT/aşırı alım yalnızca not düşer. `pozisyon_karari(..., ufuk="kisa")` parametresi; `uyari_ayar.json` → `"ufuk"` (varsayılan `orta_uzun`); kenar çubuğunda **Yatırım ufku** seçimi (Telegram da aynı ayarı okur). Ayrıca **Plan sekmesine 15 Dakikalık** grafik (10 gün, 300 mum). Test: sentetik veride yükseliş=TUT, sert düşüş=ÇIK, hafif geri çekilme kısa vadede ÇIK/TUT iken uzun vadede TUT. **Gerçek ASELS verisiyle denenmedi** (bu ortamda piyasa verisi yok); `UZUN_ATR_KAT` (=4) gerekirse değiştirilir. `aday.py` (yeni giriş taraması) hâlâ kısa vadeli kuralla çalışır. `analiz.py`, `app.py`, `uyari.py` |
| v1.25 | 05.12.2026 | Günlük veri süresi seçenekleri: **6 ay (varsayılan) / 1 yıl / 2 yıl / 3 yıl** (Yahoo `6mo`). Plan ve Grafik sekmeleri. `app.py`; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.24 | 05.12.2026 | **Kök neden bulundu (gerçek Chromium + Lightweight Charts 4.2.0 ile yeniden üretildi):** trend çizgisinde 1. noktayı tıklayınca fare hareketinde `onizleme.setData` imleç olayını yeniden tetikliyor → `Maximum call stack size exceeded`; araç "2. noktayı tıkla"da takılıyor, çizgi oluşmuyor, düğmeler tepkisiz görünüyor (v1.15'ten beri olası). Düzeltme: önizleme işleyicisinde yeniden giriş kilidi (`onizKilit`) + aynı noktada tekrar çizmeme (`sonOnizAnh`). Ek: **Son çizgiyi/Seçili/Tümünü sil** çizim modundayken önce modu kapatır, boşken "Silinecek çizgi yok / önce bir çizgi seç" der; seçili çizgi **Delete/Backspace** ile silinir. Test: çiz (iki tık, aralarında ≥600 ms), listeden seç, Seçili sil, Son sil, Delete tuşu, sunucuyla dosyaya yazma (`{"TEST": []}`) çalıştı. `app.py`; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.23 | 05.12.2026 | **v1.22 hatası:** süre seçimi veriyi çekiyordu ama `analiz.grafik_verisi(n=150)` yalnızca **son 150 mumu** çiziyordu (3 yıl seçilince de ~7 ay görünüyordu; ekran görüntüsüyle doğrulandı). `tv_grafik_ciz(..., n=150)` parametresi eklendi; günlükte `n=800` (3 yıl ≈ 750 mum), gün içinde 150. `app.py`; `uyari.py`/`aday.py` yalnızca sürüm etiketi. Gerçek ekranda denenmedi |
| v1.22 | 05.12.2026 | **Günlük grafik veri süresi:** Plan sekmesi ve Grafik sekmesinde günlük seçilince "Günlük veri süresi: 1 yıl / 2 yıl / 3 yıl" seçeneği (varsayılan **2 yıl**; Yahoo `period` = `1y/2y/3y`). Gün içi grafikler aynı. Grafik anahtarı süreyi içerir. Göstergeler/kurallar (`veri_cek(...,"1y",...)` ile hesaplanan piyasa nabzı, tarama) değişmedi. `app.py`; `uyari.py`/`aday.py` yalnızca sürüm etiketi. Gerçek ekranda denenmedi |
| v1.21 | 05.12.2026 | v1.20'deki başlık satırı tarihi kullanıcının istediği değildi (ekran görüntüsünde görünmedi). Asıl istek: alttaki eksen etiketi gibi **tarih/saat, düşey çizginin üstünde** de olsun. Grafiğin tepesinde imleci izleyen koyu etiket (`ZE`, `zEtiket()`, `tzy()`); günlükte `04.12.2026`, gün içinde `04.12.2026 15:35`; hem ana hem plan grafiğinde. `app.py`; `uyari.py`/`aday.py` yalnızca sürüm etiketi. Gerçek tarayıcıda denenmedi |
| v1.20 | 05.12.2026 | Grafiğin üstündeki A/Y/D/K satırının başında **düşey imlecin tarih/saati** (günlükte yalnız tarih `05.12.2026`, gün içinde `05.12.2026 14:30`); imleç dışındayken son mum. `app.py` (`tzy()`, iki şablonun `legend()`); `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.19 | 05.12.2026 | **Trend çizgisi: v1.18 gerçek kullanımda işe yaramadı** (çizgi kaydolmadı, dosya oluşmadı, uyarı çıkmadı). Ekran görüntüsünden çıkarım: araç çubuğu "2. noktayı tıkla" durumunda, "Çizgiler (0)" idi; yani çizgi **hiç oluşmuyor/kaydedilmiyor** (silinme değil). Yapılanlar: (1) çizgi oluşturma akışı önce **kaydeder**, sonra çizer; her adım `try/catch` içinde, hata araç çubuğunda yazılır; (2) tıkta konum alınamazsa son imleç konumu kullanılır, son mumun sağına (gelecek bölge) tıklama son muma oturur, sessiz `return` yerine açıklayıcı mesaj; (3) araç çubuğunda renkli **"Kayıt: dosya ✓ (N çizgi)" / "✗ (...)"** göstergesi (açılışta sunucuyu yoklar); (4) sayfadaki JS hataları ipucu satırında görünür. Kök neden **hâlâ doğrulanmadı**; kullanıcı yeni göstergeyi bildirecek. `app.py` değişti; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.18 | 05.12.2026 | **Trend çizgisi kalıcılığı (hata düzeltmesi):** hisse değişince çizgiler siliniyordu (v1.17'nin tarayıcı kaydı yetmedi; ekran görüntüsüyle doğrulandı). Artık çizgiler **`trend_cizgileri.json`** dosyasında, hisse bazında saklanır: `app.py` açılışta yerel kayıt sunucusu (`127.0.0.1:8765`, `trend_sunucu_baslat`) başlatır, grafik her değişiklikte buraya yazar; Python grafik verisine kayıtlı çizgileri gömer (`analiz.trend_oku/trend_yaz`). Tarayıcı kaydı yedek olarak kalır; eski tarayıcı çizgileri dosyaya otomatik taşınır. `app.py`, `analiz.py` değişti; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.17 | 05.12.2026 | **Gösterge paneli ve trend kaydı:** (1) panelde **☐ Tümünü kapat / ☑ Tümünü aç** (tek tık, hemen kaydeder; trend çizgisi aracı hariç); (2) **↩️ Varsayılan** artık tüm kutular kapalıyken de hepsini işaretli getirir (kutu anahtarları sürüm sayacı `gstver` ile yenilenir; eski anahtar eski değeri tarayıcıda tutuyordu); (3) trend çizgileri `localStorage`'a **hem iframe hem üst sayfa** deposuna yazılır, açılışta en çok çizgisi olan okunur, sayfa kapanırken yeniden yazılır: çizgi yalnızca sen silince/değiştirince gider. `app.py` değişti; `uyari.py`/`aday.py` yalnızca sürüm etiketi, `analiz.py` değişmedi |
| v1.16 | 04.12.2026 | **Trend çizgisi düzeltmeleri:** (1) silme/seçme: "Tümünü sil" onayı artık zamanlayıcısız açık **Evet/Vazgeç** düğmeleri, **↩ Son çizgiyi sil** tek tık, **Çizgiler listesi** ile seçme, grafikten seçmede eşik 12 px + kütüphanenin isabet bilgisi + mesafeyi yazan tanılama mesajı, seçili çizgi kalınlaşmaz (uçlarına daire konur); (2) **kalınlık 1/2/3 px** ve **düz/kesik/noktalı** tip (varsayılan 1 px); (3) **sağa uzatma son mumun ötesine** (gelecek bölge, 0-60 bar, varsayılan 20; hafta sonu/seans dışı atlanır) ve **sola uzatma**; seçili çizginin özellikleri sonradan değiştirilebilir. `analiz.py`, `app.py` değişti; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.15 | 04.12.2026 | **Trend çizgisi aracı:** grafiğin üstünde araç çubuğu (✏️ Trend çizgisi, renk, sağa uzat, 🗑 Seçili, Tümünü sil); iki muma tıklayarak çizilir, tepe/dibe mıknatıs, önizleme, seçme/silme, en çok 30 çizgi/hisse. Çizgiler **tarayıcıda (localStorage)** hisse bazında saklanır, tüm zaman dilimlerinde ortaktır; bota/kurallara girmez. Ayar: `gosterge_ayar.json` → `trend` ve panelde "Trend çizgisi aracı" satırı. `analiz.py`, `app.py` değişti; `uyari.py`/`aday.py` yalnızca sürüm etiketi |
| v1.14 | 04.12.2026 | **Gösterge ayar sistemi:** kenar çubuğunda "📈 Gösterge Ayarları"; her gösterge (Bollinger, EMA12, EMA50, **SMA14, SMA50** (yeni), VWAP, hacim, CCI, RSI, Momentum) tek tek açılıp kapatılır, rengi değişir; Bollinger/EMA/CCI/RSI uzunluk ve eşikleri kurallara da uygulanır. Ayar `gosterge_ayar.json`'da; yoksa varsayılanlar (= v1.13 değerleri). Varsayılanda tüm çıktılar v1.13 ile birebir aynı (karşılaştırmayla doğrulandı). EMA50 kaldırılmadı. `analiz.py`, `uyari.py`, `app.py` değişti; `aday.py` yalnızca sürüm etiketi |
| v1.13 | 03.12.2026 | **Aday süzgecine asgari kazanç/risk filtresi (`aday.py`):** `MIN_KR = 1.2`; (hedef − fiyat) / (fiyat − stop) altındaysa aday elenir, sebep "kazanç/risk düşük" olarak Elenenler listesinde görünür. Harici bir yapay zekânın kod eleştirisi incelendi, yalnızca bu öneri uygulandı (aşağıda). Diğer dosyalarda yalnızca sürüm numarası; `analiz.py` değişmedi. Bu dokümana **devir teslim bölümü** (dosya ağacı, fonksiyon imzaları, son adım) eklendi |
| v1.12 | 03.12.2026 | **Gün içi uyarılar (`uyari.py`):** elde tutulan hisseler için 5 dk'da bir (10:20-17:50) (1) **EMA50 altı çıkış uyarısı** (canlı fiyat bugün günlük EMA50'yi aşağı kesince, 11:00/14:00 kontrolünü beklemeden), (2) **ORB giriş uyarısı** (uygulamadaki tüm kritik koşullar sağlanınca; ilave lot, ORB stop = OR orta noktası, hedef 1.5R), (3) **ORB stop uyarısı** (giriş bildirildiyse). Portföy tablosunda "Stop" sütunu **"Günlük stop"** adını aldı (ORB stop'undan ayrı olduğu belli olsun). `analiz.py` değişmedi |
| v1.11 | 30.11.2026 | **Portföy tablosu:** sayılar Türkçe biçimde (binlik nokta, ondalık virgül: 2.244,78; tutarlar 2 ondalık); **"Alış fiyatları"** (her alış `lot @ fiyat`) ve **"Alış maliyeti (TL)"** sütunları "Ort. maliyet"in soluna eklendi (v1.10'daki "Maliyet (TL)" bu sütuna dönüştü). Yalnızca `app.py` işlevsel olarak değişti |
| v1.10 | 30.11.2026 | **Portföy tablosuna "Maliyet (TL)" sütunu** (hissedeki toplam alış tutarı, alış komisyonu dahil; "Değer (TL)"nin solunda). Yalnızca `app.py` işlevsel olarak değişti; diğer dosyaların yalnızca sürüm satırı |
| v1.9 | 30.11.2026 | **Portföy tablosu:** kâr ve kâr yüzdesi yeşil, zarar ve zarar yüzdesi kırmızı; bugün yükselen hissenin başına yeşil ▲, düşenin başına kırmızı ▼ (yeni "Bugün (%)" sütunu). Üstteki "Gerçekleşmemiş K/Z" kutusunda zarar yeşil yukarı okla görünüyordu, düzeltildi. Yalnızca `app.py` işlevsel olarak değişti; diğer dosyaların yalnızca sürüm satırı |
| v1.8 | 28.11.2026 | **Günlük portföy özeti** (hafta içi 18:45, `/ozet`, `--ozet-gonder`), **iz süren stop bildirimi** ("stop'u şuraya çekin"), **işlem saati** (isteğe bağlı, Portföy formlarında; Telegram'da "Son alış: tarih saat"). **Hata düzeltmesi:** v1.7'de `uyari_ayar.json` → `aday_saati` yok sayılıyordu (`ayar_yukle` bilinmeyen anahtarı atıyordu), düzeltildi |
| v1.7 | 28.11.2026 | **Otomatik günlük aday taraması:** `uyari.py` açıkken hafta içi her gün kapanıştan sonra (varsayılan 18:30, `uyari_ayar.json` → `aday_saati`) BIST 100 taranıp sonuç Telegram'a kendiliğinden gelir; elle `/aday` yazmaya gerek kalmaz. `python uyari.py --aday-gonder` ile hemen deneme. Adaylar `uyari_gecmis.csv`'ye de yazılır |
| v1.6 | 28.11.2026 | **Aday taramasında elde tutulan hisseler de taranır:** aday çıkarsa `📦 ELİNİZDE` notu, lot/maliyet/K-Z ve pozisyon kararına göre **➕ ekleme düşünülebilir (en çok N lot)** ya da **⛔ ekleme önerilmez** satırı. İzleme listesi hâlâ taranmaz (yalnızca BIST 100) |
| v1.5 | 28.11.2026 | **Aday taraması (`/aday`), yalnızca BIST 100:** `analiz.py`'e `EVREN` (BIST 100, 01.10.2026-31.12.2026 listesi) ve `gunluk_simulasyon` (günlük mumlarla 10.000 yollu simülasyon) eklendi; `aday.py` yalnızca BIST 100'ü tarar; `/aday` ve `python uyari.py --aday`. Önceki akşamki İş Yatırım tarih düzeltmesi ve `kaynak_karsilastir.py` bu sürüme dahil |
| v1.4 | 28.11.2026 | Telegram mesajlarında her hisse için **ışık (🟢🟡🟠🔴⚪) + açıklama**: elde olmayan hissede "şimdi ne yapmalı, ne zaman girilir, ne olursa vazgeçilir"; elde olanda "ne zaman çıkılır, kâr al, dikkat". Sattığınız hissede son satış ve satıştan beri değişim. Uzun mesajlar hisse bloğu ortasından bölünmez |
| v1.3 | 28.11.2026 | Hata düzeltmesi: `uyari.py` "token boş veya biçimi hatalı" ile kapanıyordu. Token konsoldan girilebilir, hata mesajı ayrıntılı, anahtar temizleme; `hisseler.txt` eski biçimde (`THYAO pozisyonda 333,75 ...`) iken sayılar ve "izle" sözcüğü hisse kodu sanılıyordu, düzeltildi |
| v1.2 | 28.11.2026 | Telegram uyarı programı (`uyari.py`): `hisseler.txt` izleme listesi, durum değişince AL / ÇIK / BEKLE bildirimi, Telegram komutları |
| v1.1 | 24.11.2026 | Göstergeli grafiğe TradingView tarzı Momentum (10) bölmesi |
| v1.0 | 24.11.2026 | Giriş çizgisi ince ve yeşil; sürüm numarası arayüze ve dokümana eklendi |
| (numarasız) | 22.11.2026 | Kapanan pozisyonlar ve toplam K/Z, grafiklere hacim, aranabilir hisse ekleme |
| (numarasız) | öncesi | Hisse kartları, işlem düzeltme, İş Yatırım verisi, Araştırma sekmesi, Portföy sekmesi, hızlı giriş paneli |


## Devir teslim (v1.35): yeni oturuma taşımak için

**Son adım:** v1.35 teslim edildi (elle kod ekleme formu; **ilk iş:** XAUUSD, XAGUSD, XAUTRYG, XAGTRYG'yi formdan ekle; önceki: v1.34 altın/gümüş takibi; **ilk iş:** dört kodu listeye ekle, grafik ve Telegram `/XAUUSD` dene; önceki: v1.33 SMA200 altı ÇIK kuralı yükselen hissede kaldırıldı; **ilk iş:** Telegram'da `/ASELS`; önceki: v1.32 ASELS yükselirken yarısını sat uyarısı düzeltildi; **ilk iş:** yeni `analiz.py` ile Telegram'da `/ASELS` komutunu dene, kararı ve açıklamayı kontrol et; önceki: v1.31 gösterge paneli anlık kayıt: renk değişimi artık hemen uygulanır; **ilk iş:** kenar çubuğu → Gösterge Ayarları → bir rengi değiştir, grafiğin hemen değiştiğini doğrula; Enter gerektiren sayı kutularını dene; önceki: v1.30 Bollinger zemin rengi; önceki: v1.29 Bollinger orta çizgisi sarı/kalın; önceki: v1.28 Türkçe sayı biçimi; önceki: v1.27 düşüş kanıt skoru; önceki: v1.26 orta/uzun vade pozisyon kararı + 15 dk plan grafiği; **sıradaki:** aday taramasını da orta/uzun vadeye uyarlamak, ASELS'i yeni kararla gerçek ekranda kontrol etmek; önceki: v1.25 günlük süre: 6 ay varsayılan; önceki: v1.24 trend aracı döngü düzeltmesi + silme; önceki: v1.23 1/2/3 yıl düzeltmesi; önceki: v1.22 günlük grafik 1/2/3 yıl seçimi; önceki: v1.21 imleç tepesinde tarih/saat etiketi; önceki: v1.20 başlık tarihi; v1.19 trend çizgisi tanılama ve sağlamlaştırma; v1.18 sunucu dosyası kaydı gerçek kullanımda çalışmadı). **Sıradaki hedef:** (v1.19) grafiğin üstündeki **"Kayıt: dosya ✓/✗"** yazısını ve çizgi çizerken ipucu satırının metnini bildir; ✗ ise sunucu (port 8765) sorunu, ✓ ama çizgi yoksa tıklama/çizim sorunu. Sonra: (v1.18) ASELS'te trend çizgisi çiz → TUPRS'a geç → ASELS'e dön: çizgi kalmalı; F5 sonrası da kalmalı; klasörde `trend_cizgileri.json` oluşmalı; araç çubuğunda "Kayıt sunucusuna ulaşılamadı" çıkarsa bildir. (v1.17) Gösterge Ayarları → **Tümünü kapat** → grafik boşalıyor mu; **Varsayılan** → tüm kutular işaretli dönüyor mu; trend çizgisi çiz, hisse/zaman dilimi değiştirip geri dön, F5 yap: çizgi kalıyor mu (kalmazsa araç çubuğundaki "Tarayıcı kaydı kapalı" uyarısını bildir: kayıt sunucu dosyasına taşınır). Ardından v1.16 denemeleri: Grafik sekmesinde trend çizgisi çiz; çizgiyi **grafikten tıklayarak** seç (başarısız olursa ipucu satırı en yakın çizginin kaç piksel uzakta olduğunu yazar: bu sayıyı bildir), listeden seç, kalınlığı 1 px yap, sağa uzatmanın gelecek bölgeye geçtiğini gör, sayfayı yenile (F5) ve çizgilerin **kalıp kalmadığına** bak. Sonra `analiz.py` → `gunluk_backtest`'e "trend içi geri çekilme" kuralını ekleyip iki sinyal türünü ayrı ölçmek (v1.17 adayı); ardından `uyari.py` → gün içi ORB ayarlarını `uyari_ayar.json`'a taşımak.

**Klasör ağacı (`D:\trading\fibabanka`):**
```
fibabanka/
├── app.py                 Streamlit arayüzü
├── analiz.py              hesaplama kütüphanesi (Streamlit'siz)
├── aday.py                BIST 100 aday taraması
├── uyari.py               Telegram botu + zamanlayıcı
├── kaynak_karsilastir.py  Yahoo / İş Yatırım karşılaştırma (yüklenmedi, v1.5'ten)
├── BIST_Analiz.bat        streamlit run app.py
├── Uyari_Baslat.bat       python uyari.py
├── hisseler.txt           izleme listesi
├── evren.txt              (isteğe bağlı) BIST 100 listesi
├── trend_cizgileri.json   (v1.18) elle çizilen trend çizgileri, hisse bazında; silme = grafikten silmek
├── gosterge_ayar.json     (ilk Kaydet'te oluşur) gösterge uzunluk/renk/aç-kapa ayarı
├── portfoy.json (+.bak)   işlemler, stop/hedef
├── telegram_ayar.json     token, chat_id (GİZLİ)
├── uyari_ayar.json        kasa, risk, saatler (aday_saati, ozet_saati)
├── uyari_durum.json       botun hafızası
├── uyari_gecmis.csv       gönderilen uyarılar
└── karsilastirma.csv      kaynak_karsilastir çıktısı
```
(`uyari_bot.py`, `BIST_Uyari.bat` eski, silinebilir.)

**Python dosyaları: 1 satırlık görev ve fonksiyon imzaları** (`ast` ile koddan üretildi; tür ipucu olmayanlarda dönüş `?`):

### `analiz.py`: BIST gün içi (5 dk) analiz fonksiyonları.

- `fiyat_adimi(fiyat: float) -> float`: Borsa İstanbul pay fiyat adımı (tick) tablosu.
- `tikle(fiyat: float, yon: str='yakin') -> float`
- `bir_adim(fiyat: float, yon: int) -> float`: Fiyatı bir fiyat adımı (tick) yukarı (+1) veya aşağı (-1) kaydırır; adım bandı geçişlerind
- `sayi_oku(metin) -> ?`: Elle girilen fiyatı sayıya çevirir: '312,50', '312.5', '1.234,50', '312,5 TL', '₺312,5'. O
- `girdi_kontrol(tavan: float, taban: float, fiyat: float, yahoo_fiyat: float) -> ?`: Elle girilen değerler için yazım hatası uyarıları (boş liste = sorun görünmüyor).
- `seans_filtrele(df: pd.DataFrame) -> pd.DataFrame`
- `slot_hesapla(saat: str) -> int`
- `bugun_or(df: pd.DataFrame) -> ?`: Verideki son işlem gününün 10:00-10:15 tavan/tabanı.
- `vwap(df: pd.DataFrame) -> pd.Series`: Her gün sıfırlanan VWAP.
- `rvol(df: pd.DataFrame) -> ?`: Bugünkü kümülatif hacim / geçmiş günlerin aynı saate kadarki ortalaması.
- `_tr(h, l, c) -> ?`
- `atr_son(df, n=14) -> ?`: Son n adet 5 dk mumun ortalama gerçek aralığı (ATR).
- `orb_backtest(df, stop_modu='or_orta', hedef_r=1.5, son_giris='14:00', maliyet=0.0005, min_risk_yuzde=0.2, rvol_esik=0.0, giris_modu='kirilim', be_r=None, maks_fitil=1.0, maks_kovalama=0.5, retest_bar=12) -> ?`: Geçmiş her günde aynı kuralı uygular.
- `ozet(islemler: pd.DataFrame, gun_sayisi: int) -> ?`
- `parametre_tara(df, maliyet=0.0005, min_risk_yuzde=0.2, egitim_orani=0.7) -> ?`: Kombinasyonları dener. Günlerin ilk %70'i EĞİTİM, son %30'u SINAMA olarak ayrılır.
- `slot_havuzu(df: pd.DataFrame) -> pd.DataFrame`: Her 5 dk'lık mumun (aynı gün içi) bir önceki kapanışa göre getirisi, yüksek ve alçak oranı
- `simulasyon(df, giris, stop, hedef, baslangic_slot, n_sim=10000, maliyet=0.0005, trend_sifirla=True, seed=7) -> ?`: Günün kalanını, aynı saat dilimindeki gerçek 5 dk mumlarından (kapanış + yüksek + alçak)
- `baslik_puani(baslik: str) -> int`
- `haber_getir(kod: str, adet: int=6, zaman_asimi: int=6) -> ?`
- `gosterge_dogrula(ham) -> ?`: Ham sözlüğü (dosyadan ya da arayüzden) doğrular. Döner: (temiz ayar, hata listesi). Eksik/
- `gosterge_yukle(yol=None) -> ?`: gosterge_ayar.json'u okur. Döner: (ayar, hata listesi). Dosya yoksa varsayılanlar ve hatas
- `_gosterge_imza(yol) -> ?`
- `gosterge_ayar(yol=None) -> ?`: Geçerli gösterge ayarı (dosya değişince otomatik yenilenir; hem uygulama hem bot bir sonra
- `gosterge_hatalari() -> ?`: Son okumadaki uyarılar (bozuk dosya, geçersiz değer). Boşsa sorun yok.
- `gosterge_kaydet(ayar, yol=None) -> ?`: Doğrular ve atomik yazar. Döner: (başarılı mı, hata listesi). Hata varsa HİÇBİR ŞEY yazılm
- `gosterge_hesap_imzasi(ayar=None) -> ?`: Hesabı (kural sonuçlarını) etkileyen değerler; değişince önbellekteki araştırma sonuçları 
- `cci_esik() -> ?`
- `ema_n(uzun=False) -> ?`
- `ema_adi(uzun=False) -> ?`: 'EMA12' / 'EMA50' (ayara göre). Mesajlarda sabit yazı yerine bu kullanılır.
- `_ema(seri, n) -> ?`
- `_koyulastir(renk, oran=0.25) -> ?`: Yazı okunabilsin diye çizgi rengini biraz koyulaştırır (açık pembe gibi renkler beyazda ok
- `bollinger(kapanis: pd.Series, n=None, k=None) -> ?`: (orta, üst, alt, %B). TradingView ile aynı: popülasyon standart sapması. n ve k verilmezse
- `cci(df: pd.DataFrame, n=None) -> pd.Series`
- `rsi(kapanis: pd.Series, n=None) -> pd.Series`
- `grafik_verisi(df, giris=None, stop=None, hedef=None, vwap_goster=False, canli=None, n=150, kod=None) -> ?`: Fiyat grafiği için JSON'a çevrilebilir veri: mumlar + AYARDA AÇIK çizgiler (Bollinger, EMA
- `_yukari_gecis(seri: pd.Series, seviye: float, n: int) -> bool`
- `_asagi_gecis(seri: pd.Series, seviye: float, n: int) -> bool`
- `gunluk_sinyal(df: pd.DataFrame, esik=None, geri: int=3) -> ?`: Günlük mumlardan AL / SAT / İZLE kararı. İlke: bant dibi veya tepesi TEK BAŞINA sinyal değ
- `gunluk_backtest(df, esik=None, geri=3, maks_gun=15, maliyet=0.0005) -> ?`: Dip dönüşü kuralının geçmişi: CCI -esik'i yukarı geçer + kapanış yükselir -> ertesi gün aç
- `gunluk_simulasyon(df, giris, stop, hedef, n_sim=10000, gun=15, maliyet=0.0005, trend_sifirla=True, seed=7) -> ?`: Günlük mumlarla 'bu işlem bugün açılsaydı' simülasyonu (aday taraması için).
- `piyasa_nabzi(df) -> ?`: BIST 100 günlük verisinden risk rejimi. Oynaklık: son 10 günün RMS getirisi / son 1 yılın 
- `veri_kalitesi(df, simdi) -> ?`: 5 dk veri için basit sağlık kontrolleri. simdi: Türkiye saati, tz'siz datetime.
- `temel_ozet(info: dict) -> ?`: Yahoo'nun temel verilerinden bilgi amaçlı tablo + dikkat bayrakları. BIST için eksik/hatal
- `_isy_tarih(x) -> ?`
- `isy_gunluk(kod: str, baslangic: str='01-01-1995', bitis=None, zaman_asimi: int=25, acici=None) -> ?`: İş Yatırım 'Tarihsel Fiyat Bilgileri' sayfasının arka plandaki veri adresinden günlük veri
- `dip_serisi(df: pd.DataFrame) -> pd.Series`: Her gün için 'dipten dönüş' (üçü birden): son 2 günde Bollinger alt banda iğne + bant için
- `dip_donus_var(df) -> ?`: Son günde dipten dönüş var mı? Varsa iğne dibini (son 3 günün en düşüğü) verir.
- `_durum(n, t, ex, n_te, ex_te) -> ?`
- `gosterge_arastir(df, maliyet=0.0005, bekleme=5, ana_ufuk=10) -> ?`: Bir hissenin alınabilen tüm günlük geçmişinde dip-dönüşü kurallarını ayrı ayrı sınar.
- `_aylik_getiri(kapanis: pd.Series) -> pd.Series`
- `mevsimsellik(df, endeks=None, simdi=None) -> ?`: Ay bazlı getiri (içinde bulunulan ay hariç). endeks verilirse (XU100) 'fazla getiri' de he
- `portfoy_hesapla(islemler) -> ?`: Ağırlıklı ortalama maliyet yöntemi. islemler: [{'id','tarih','kod','yon','lot','fiyat','ko
- (app.py) `tr_s(x, d, isaret) -> str`: Türkçe sayı biçimi (v1.28).
- `dusus_kanitlari(df, fiyat, endeks) -> tuple`: Orta/uzun vade düşüş trendi kanıtları ve ölçülebilen kriter sayısı (v1.27).
- `_swing_noktalar(seri, k, tepe) -> list`: Swing tepe/dip değerleri (v1.27).
- `uzun_vade_karar(df, lot, ort, fiyat, kasa, tek_hisse_yuzde, max_kayip_tl, stop_k, hedef_k, cikis_kom, gosterge, endeks) -> dict`: Orta/uzun vade pozisyon kararı (izleyen stop, SMA50/200) (v1.26).
- `pozisyon_karari(df, lot, ort, fiyat, kasa, tek_hisse_yuzde, max_kayip_tl, stop_k=None, hedef_k=None, cikis_kom=0.0, gosterge=None) -> ?`: Eldeki bir pozisyon için kural tabanlı uyarı. df: günlük OHLC. Öncelik sırası:
- `portfoy_yukle(yol) -> ?`: portfoy.json'u okur. Dosya yoksa boş portföy; bozuksa HATA FIRLATIR (üzerine yazıp veri ka
- `portfoy_kaydet(yol, veri) -> ?`: Atomik yazım (önce geçici dosya, sonra yer değiştirme) + önceki sürümün .bak yedeği.
- `saat_oku(metin) -> ?`: İşlem saati girişi: '10:35', '10.35', '1035' -> '10:35'. Boş -> '' (saat isteğe bağlı). Ge
- `kod_temizle(kod) -> ?`: 'thyao', ' THYAO.IS ' -> 'THYAO'. Geçersiz kodda None döner.
- `_atomik_yaz(yol, metin) -> ?`
- `_trend_kod(kod) -> ?`: Hisse kodunu dosya anahtarı için temizler (v1.18).
- `_trend_gecerli(c) -> bool`: Çizgi kaydı geçerli mi (v1.18).
- `trend_oku(kod) -> list`: trend_cizgileri.json'dan hissenin çizgileri (v1.18).
- `trend_yaz(kod, liste) -> int`: Hissenin çizgilerini dosyaya yazar, diğerlerine dokunmaz (v1.18).
- `liste_yukle(yol) -> ?`: hisseler.txt'yi okur. Dosya yoksa None (çağıran varsayılanla oluşturur). Satır başına bir 
- `liste_kaydet(yol, kodlar) -> ?`
- `ayar_yukle(yol) -> ?`: uyari_ayar.json + varsayılanlar. Dosya yoksa/bozuksa varsayılanlar (bozuksa ikinci değer h
- `ayar_guncelle(yol, **degerler) -> ?`: Verilen anahtarları dosyaya yazar (diğerlerine dokunmaz). Değişiklik yoksa yazmaz. Döner: 

### `aday.py`: Aday taraması (v1.16): yalnızca BIST 100 hisselerini (analiz.EVREN ya da evren.txt) günlük kurallarla tarar, geçmiş sınaması ve 10.000 yollu

- `_tl(x, o=0) -> ?`
- `_fy(x) -> ?`
- `_emojisiz(t) -> ?`
- `evren(ozel=None) -> ?`: Taranacak kodlar: yalnızca BIST 100 (analiz.EVREN; evren.txt varsa `ozel` olarak o). İzlem
- `_degerlendir(kod, df, g, tr, plan_fn, dip_fn, ayar, carpan) -> ?`: AL sinyali veren bir hisseyi süzer. Döner: (aday sözlüğü, None) veya (None, elenme sebebi)
- `tara(kodlar, veri_fn, plan_fn, dip_fn, ayar, carpan, bugun, isci=6, elde_fn=None) -> ?`: kodlar: taranacaklar. veri_fn(kod) -> (df|None, sebep); plan_fn(df, fiyat, ayar, carpan); 
- `aday_blok(i, a) -> ?`
- `metin(s, en_fazla=5, simdi=None) -> ?`: Tarama sonucunu Telegram metnine çevirir (bloklar boş satırla ayrılır).

### `uyari.py`: BIST uyarı programı (v1.16): izleme listesindeki ve portföydeki hisseleri günlük kurallarla kontrol eder,

- `simdi_tr() -> ?`: Makinenin saat dilimine bakmadan Türkiye saati (UTC+3).
- `log(*parca) -> ?`
- `tl(x, ondalik=0) -> ?`
- `fiyat_yaz(x) -> ?`
- `json_oku(yol, varsayilan) -> ?`
- `json_yaz(yol, veri) -> ?`
- `_satirlara_bol(blok, sinir) -> ?`
- `mesaj_bol(metin, sinir=3800) -> ?`: Telegram sınırı (4096) için metni böler. Önce boş satırla ayrılmış bloklara (bir hisse = b
- `_token_temizle(ham) -> ?`: Boşluk, tırnak, <> ve baştaki 'bot' önekini (api adresinden kopyalayınca gelir) atar.
- `telegram_hazirla(interaktif=True) -> ?`: telegram_ayar.json'u okur; yoksa şablon oluşturur. chat_id yoksa (konsolda) sizden onay al
- `gunluk_veri(kod, taze=False) -> ?`: Yahoo günlük mumlar (2 yıl). Hata/boş: (None, sebep). Kısa süreli bellek önbelleği.
- `dip_durumu(kod) -> ?`: Dip-dönüşü kuralının bu hissedeki uzun geçmiş sonucu (uyuyor/uymuyor/belirsiz/None). Portf
- `risk_carpani(ayar) -> ?`: BIST 100 oynaklığına göre risk çarpanı (uygulamadaki 'otomatik risk' ile aynı).
- `acik_pozisyonlar() -> ?`: Döner: (açık pozisyonlar {kod: {lot, maliyet, ...}}, hedefler, hata metni).
- `seviyeler(df) -> ?`: Açıklamalarda kullanılan fiyat seviyeleri: EMA12, EMA50, Bollinger orta/üst/alt bant, önce
- `satis_gecmisi() -> ?`: Portföydeki her hissenin SON satışı: {kod: {Tarih, Lot, Satış, K/Z (TL), K/Z (%)}}. Okunam
- `son_alislar() -> ?`: Portföydeki her hissenin SON alışı: {kod: {tarih, saat}} (saat yoksa boş). Okunamazsa boş.
- `alim_plani(df, fiyat, ayar, carpan) -> ?`: AL sinyalinde örnek plan: stop = önceki 5 günün dibi, hedef = Bollinger orta bandı, lot = 
- `degerlendir(ayar, tazele=False) -> ?`: Tüm izlenen ve elde tutulan hisseleri değerlendirir.
- `plan_satirlari(s) -> ?`
- `elde_metni(e, ayrinti=True) -> ?`
- `izlenen_metni(s) -> ?`
- `_emojisiz(metin) -> ?`
- `_tarih_yaz(t) -> ?`
- `izlenen_detay(s) -> ?`: Elde OLMAYAN hisse için: ışık + durum + 'şimdi ne yapmalı, ne zaman girilir, ne olursa vaz
- `elde_detay(e) -> ?`: Elde tutulan hisse için: karar + 'ne zaman çıkılır, ne zaman kâr alınır, neye dikkat'.
- `durum_metni(d) -> ?`
- `portfoy_metni(d) -> ?`
- `ozet_metni(d, ayar, simdi=None) -> ?`: Günlük portföy özeti (v1.8): tek mesajda toplam değer, bugünkü değişim, K/Z ve her pozisyo
- `hisse_metni(kod, ayar) -> ?`: /ASELS: tek hissenin kararı (elindeyse pozisyon kararı, değilse günlük sinyal).
- `aday_tara(ayar, tg=None, chat_id=None) -> ?`: Taramayı yapar. Döner: (sonuç sözlüğü | None, Telegram metni). /aday ve zamanlanmış tarama
- `aday_metni(ayar, tg=None, chat_id=None) -> ?`: /aday komutu ve --aday: yalnızca metni döner.
- `komut_isle(metin, tg, chat_id, ayar) -> ?`: Gelen metne cevap verir. Cevap metnini döner (gönderen çağıran).
- `gecmis_yaz(kod, tur, durum, fiyat, metin) -> ?`
- `bildirimler(d, onceki, bugun) -> ?`: Önceki bildirilen duruma göre gönderilecek mesajlar. Döner: [(anahtar, yeni_durum_kaydı, m
- `stop_bildirimleri(d, onceki, bugun) -> ?`: İz süren stop (v1.8): elde tutulan hissede önerilen stop, geçerli stop'un (ya da daha önce
- `kontrol_turu(tg, ayar, durum, etiket, bayat_atla=True) -> ?`: Bir kontrol turu. Bildirimleri gönderir ve durum dosyasını günceller.
- `durum_yukle() -> ?`
- `kontrol_saatleri(ayar) -> ?`
- `zamanlanmis_kontrol(tg, ayar, durum) -> ?`: Hafta içi, saati geçmiş ve bugün yapılmamış kontrol varsa EN SONUNCUSUNU çalıştırır (kaçır
- `_gunluk_saat(ayar, anahtar, varsayilan) -> ?`: Günlük otomatik iş saati (saat, dakika) ya da None (kapalı). Geçersiz değerde varsayılan.
- `aday_saati(ayar) -> ?`
- `ozet_saati(ayar) -> ?`
- `zamanlanmis_ozet(tg, ayar, durum) -> ?`: Hafta içi, özet saati geçmişse ve bugün gönderilmediyse günlük portföy özetini yollar (gün
- `zamanlanmis_aday(tg, ayar, durum) -> ?`: Hafta içi, aday saati geçmişse ve bugün gönderilmediyse BIST 100 taramasını yapıp Telegram
- `orb_veri(kod) -> ?`: Yahoo 5 dk mumlar (1 ay). Hata/boş: None.
- `orb_plan(df5, dg, ayar, carpan, elde_deger=0.0, son_giris='14:00', min_rvol=1.2, hedef_r=1.5) -> ?`: Uygulamadaki ORB kurallarının aynısı (stop = OR orta noktası, hedef 1.5R; kritik koşullar:
- `gun_ici_uyarilar(tg, ayar, durum) -> ?`: v1.12: hafta içi 10:20-17:50, 5 dk'da bir, YALNIZCA elde tutulan hisseler için (günde en ç
- `calis(tg) -> ?`
- `main() -> ?`

### `app.py`: Streamlit arayüzü (v1.35).

- `veri_cek(sembol: str, period: str, interval: str) -> pd.DataFrame`
- `temel_al(sembol: str) -> dict`
- `haber_al(kod: str) -> ?`
- `mevsim_notu(ar, ay_no=None) -> ?`: Bu ay için tek satırlık mevsimsellik notu (yalnızca bilgi; kararı değiştirmez).
- `rsi14(kapanis: pd.Series) -> pd.Series`
- `veri_uzun(sembol: str, isy: bool=True) -> ?`: Alınabilen en eski günlük veri. Önce İş Yatırım (isy=True), olmazsa Yahoo 'max'. Döner: (d
- `arastirma_al(kod: str) -> ?`: Hisse için alınabilen tüm geçmişte gösterge sınaması + mevsimsellik (BIST 100'e göre fazla
- `canli_mum_ekle(df, canli, zaman_str) -> ?`: Elle girilen canlı fiyatı 5 dk veriye tek bir 'canlı' mum olarak ekler (yalnızca grafik iç
- `canli_mum_stili(mumlar, legend, canli_ts) -> ?`: Canlı mumu mor renkle işaretler ve imleç etiketine 'canlı' notu ekler.
- `plan_grafik_ciz(df, giris, stop, hedef, or_high, or_low, vwap_goster=True, gorunen_bar=100, canli=None, canli_ts=None) -> ?`: Sade plan grafiği: mumlar + VWAP + OR aralığı + renkli risk (kırmızı) / ödül (yeşil) bölge
- `tv_grafik_ciz(df, key_adi, giris=None, stop=None, hedef=None, vwap_goster=False, canli=None, canli_ts=None, kod=None) -> ?`: Fiyat grafiği: mum + AÇIK göstergeler (Bollinger, EMA, SMA, VWAP, hacim) ve AÇIK bölmeler 
- `trend_sunucu_baslat() -> bool`: Trend çizgileri için yerel kayıt sunucusunu (127.0.0.1:8765) bir kez açar (v1.18).
- (app.py) `_gst_kaydet(hedef) -> bool`: doğrulayıp yazar, hesap ayarı değiştiyse önbelleği temizler (v1.31).
- (app.py) `_gst_uygula(ad, alan, anahtar) -> None`: tek ayar değişince anında kaydeder (v1.31).
- (app.py) `_gst_toplu(mod) -> None`: tümünü aç/kapat/varsayılan (v1.31).
- (analiz.py) `emtia_mi(kod) -> bool`; `yahoo_gecmis(kod, period, interval, yf=None) -> DataFrame`: BIST/emtia Yahoo verisi (v1.34).
- (app.py) `_kodlari_ekle() -> None`: elle yazılan kodları listeye ekler (v1.35).
- `gosterge_ayar_paneli() -> None`: Kenar çubuğu: her göstergeyi tek tek aç/kapat, uzunluğunu ve rengini değiştir. gosterge_ay

## Amaç

Seçilen BIST hisseleri için günlük bağlam (Bollinger + CCI + RSI) ve gün içi açılış aralığı (ORB) kırılımına göre giriş/çıkış planı üretmek; stop, hedef, lot hesaplamak; her kuralı geçmişte sınamak; günlük kararları telefona Telegram ile iletmek. Hiçbir kural kâr garantisi değildir.

## v1.19'da değişenler: trend çizgisi tanılama (05.12.2026)

**Gözlem (kullanıcı, v1.18 sonrası):** çizgi çizildi, "birşey çıkmadı ve kayıt olmadı"; `trend_cizgileri.json` oluşmadı, uyarı görünmedi. v1.18 ekran görüntüsünde araç "Çiziliyor… 2. noktayı tıkla" durumunda ve "Çizgiler (0)" idi: çizgi **oluşmuyor** (ya da ikinci tık işlenmiyor). Kayıt yöntemi (dosya/tarayıcı) bu yüzden hiç çalıştırılmamış olabilir; v1.17/v1.18'in kalıcılık işi gerçek sorunu çözmemiş olabilir.

**Değişiklikler (yalnızca `app.py` JS):** tıklama işleyicisi `try/catch` içinde; çizgi önce listeye ve kayda alınır (`kaydet()`), sonra çizilir; çizim hatası kaydı engellemez. `p.time` son mumdan büyükse (gelecek bölge) son muma oturtulur; konum hiç alınamazsa son imleç konumu (`sonImlec`) kullanılır; hâlâ yoksa ipucu satırı "Tık algılandı ama konum alınamadı" yazar. Araç çubuğunda yeşil/kırmızı **"Kayıt: dosya ✓ (N çizgi) / ✗"** göstergesi (`sunucuYokla` açılışta, `sunucuYaz` her kayıtta). Sayfa JS hataları ipucu satırında "⚠ JS hatası" olarak görünür.

**Tanı tablosu:** ✓ + çizgi çıkıyor ama kalmıyor → okuma/dosya sorunu; ✓ + çizgi hiç çıkmıyor → tıklama/çizim hatası (ipucu satırındaki mesajı bildir); ✗ → kayıt sunucusuna (127.0.0.1:8765) erişilemiyor (tarayıcı engeli ya da port dolu); "JS hatası" → mesajı bildir.

**Test:** `app.py` derleniyor, JS `node --check` geçti. **Gerçek tarayıcıda denenmedi.**

## v1.18'de değişenler: trend çizgileri sunucu dosyasında (05.12.2026)

**Sorun (kullanıcı ekran görüntüleri):** ASELS'te çizilen trend çizgisi başka hisseye (TUPRS) geçip geri dönünce siliniyordu; araç çubuğunda "Tarayıcı kaydı kapalı" uyarısı çıkmadığı halde "Çizgiler (0)" idi. v1.17'nin çoklu `localStorage` kaydı yetmedi; neden bu ortamdan görülemedi (grafik iframe'inin depolaması her yüklemede boş geliyor olabilir). **Çözüm:** tarayıcı depolamasına güvenmeyi bıraktık.

**Yeni mimari:** `app.py` → `trend_sunucu_baslat()` (`st.cache_resource`, bir kez) `127.0.0.1:8765`'te küçük bir HTTP sunucusu açar (`GET/POST /trend/<KOD>`, yalnızca yerel makine). Grafik JS'i her çizgi değişikliğinde (çiz, düzenle, sil, tümünü sil) çizgi listesini oraya POST eder; sunucu `analiz.trend_yaz` ile **`trend_cizgileri.json`**'a (hisse bazında, atomik) yazar. Grafik her çizilişinde `analiz.grafik_verisi` kayıtlı çizgileri okuyup `trend.kayit` olarak veriye gömer, JS bunları açar (sunucu dosyası önceliklidir; dosyada hiç çizgi yoksa eski tarayıcı kaydı okunur ve dosyaya taşınır). `localStorage` yedek olarak yazılmaya devam eder. Çizgi **yalnızca sen silince/değiştirince** gider; silme düğmeleri v1.16 ile aynı.

**Sınırlar:** port 8765 doluysa sunucu başlamaz (grafikte "Kayıt sunucusuna ulaşılamadı" uyarısı çıkar, çizgiler yalnızca tarayıcıda kalır); Port ayardan değişmez, `analiz.TREND_PORT`'tadır. Streamlit başka bir makineden/uzaktan açılırsa (`127.0.0.1` o makineye ait değildir) sunucuya ulaşılamaz: tarayıcı yedeği devreye girer. Çizgiler `bot` ve kurallara girmez (yalnızca görsel). Hisse başına en çok 30 çizgi. `trend_cizgileri.json`'u yedekleyin; silmeyin.

**Test (bu ortamda):** dosya katmanı (yaz/oku/hisse izolasyonu/geçersiz kaydı eleme/boşaltma) ve HTTP sunucusu (POST + GET, gerçek soket) çalıştırıldı; JS `node --check` geçti. **Gerçek Streamlit + tarayıcıda denenmedi** (iframe'den `fetch`'in `127.0.0.1`'e ulaşması, tarayıcının karma içerik/özel ağ erişimi engeli koyup koymadığı). İlk açılışta: çizgi çiz, hisse değiştir, geri dön, F5 yap; klasörde `trend_cizgileri.json` oluşmalı.

## v1.17'de değişenler: gösterge paneli ve trend kaydı (05.12.2026)

**İstek:** (1) tüm göstergeler tek seferde kapatılabilsin; (2) "Varsayılan" dendiğinde, tüm kutular kapalıyken de hepsinin işareti gelsin; (3) trend çizgisi hangi hisseye çizildiyse silinene kadar o hissede kalsın, istenince değiştirilsin/silinsin.

**1-2. Panel (`app.py` → `gosterge_ayar_paneli`):** formun üstüne **☐ Tümünü kapat** ve **☑ Tümünü aç** düğmeleri (form dışında, tek tıkta `gosterge_ayar.json`'a yazar; **trend çizgisi aracı hariç**, çünkü çizgileri gizlemek istenmez). **Varsayılan hatası:** kutu anahtarları (`gst_...`) silinse de Streamlit önyüzde eski (işaretsiz) değeri tutabiliyordu; artık anahtarlar `gst{gstver}_...` ve her Kaydet/Varsayılan/Toplu işlemden sonra `gstver` artar (kutular sıfırdan, dosyadaki değerle kurulur). Varsayılanda tüm `goster` değerleri açıktır. Önceki gibi "Görünür" yalnızca grafiği etkiler, kuralları kapatmaz.

**3. Trend kaydı (`HTML_SABLON` JS):** kayıt anahtarı hisse bazında aynı (`bist_trend_<HİSSE>`). Yeni: çizgiler hem iframe'in hem **üst sayfanın** `localStorage`'ına yazılır; açılışta tüm depolardan **en çok çizgisi olan** okunur; sayfa kapanırken (`pagehide`) yeniden yazılır; bir depo hata verirse diğeri kullanılır, hiçbiri kalmazsa araç çubuğunda uyarı çıkar. Silme/değiştirme akışı v1.16 ile aynı (↩ Son çizgiyi sil, 🗑 Seçili, Tümünü sil → Evet/Vazgeç, listeden seçip düzenleme).

**Kod değişiklikleri:** `app.py` (panel, trend depolama, `APP_SURUM = "1.17"`). `uyari.py`, `aday.py`: yalnızca sürüm etiketi. `analiz.py` değişmedi.

**Test (bu ortamda):** dört dosya derleniyor; grafik şablonundaki JavaScript `node --check` ile geçti. **Panel (Streamlit) ve trend kalıcılığı gerçek tarayıcıda denenmedi.** Çizgilerin neden kaybolduğu bu ortamdan **teşhis edilemedi** (en olası neden: iframe'in `localStorage`'ı); çoklu depolama bunu azaltır ama garanti etmez. Yine kaybolursa araç çubuğundaki uyarıyı bildir: çözüm çizgileri sunucu dosyasına (`trend_cizgileri.json`) taşımaktır.

## v1.16'da değişenler: trend çizgisi düzeltmeleri ve yeni özellikler (04.12.2026)

**Kullanıcı geri bildirimi (v1.15 gerçek kullanımı):** (1) çizilen çizgiler seçilip silinemiyor: "Tümünü sil" ilkinde "Emin misin" diyor, onaylayınca silmiyor; sonra da çizgi seçilmiyor; (2) çizgi daha ince çizilebilmeli; (3) çizgi noktalardan, özellikle 2. noktadan, bir miktar daha uzağa (gelecek bölgeye) uzanmalı ki sonraki fiyat hareketlerinin çizgiyi aşıp aşmadığı görülsün.

**1. Seçme ve silme.** Nedenler gerçek tarayıcıda **doğrulanamadı** (sahte ortamda v1.15 çalışıyordu); en olası neden: "Emin misin?" durumu 3 sn sonra kendiliğinden sıfırlanıyordu, yavaş ikinci tık yeniden "ilk tık" sayılıyordu. Yapılanlar: zamanlayıcı kaldırıldı; **"Tümünü sil"** artık açık **"Evet, hepsini sil" / "Vazgeç"** düğmeleri gösterir (çizim kipine geçmek ya da seçim yapmak bekleyen onayı iptal eder); **"↩ Son çizgiyi sil"** tek tıkla (onaysız) siler; **"Çizgiler" listesi** (açılır kutu) ile çizgi seçilir (grafikte isabet sorunu olsa bile çalışır); grafikten seçmede isabet eşiği 8 → **12 px**, ayrıca kütüphanenin kendi isabet bilgisi (`hoveredSeries`) kullanılır; seçilemezse ipucu satırı **"Çizgi bulunamadı (en yakın N px uzakta; 12 px içine tıkla)"** yazar (gerçek tarayıcıdaki sorunu teşhis etmek için). Seçili çizgi artık **kalınlaşmaz**; iki ucu daire ile işaretlenir.

**2. İnce çizgi.** Araç çubuğunda **Kalınlık: 1 px (ince) / 2 / 3** ve **Tip: Düz / Kesik / Noktalı**; varsayılan **1 px düz** (ayardan değişir). 1 px, grafik kütüphanesinin alt sınırıdır; daha hafif görünüm için kesik/noktalı tip kullanılır. Eski (v1.15) kayıtlar 1 px olarak açılır.

**3. Uzatma.** **Sağa uzat** (varsayılan açık) çizgiyi son muma kadar **ve ötesine, gelecek bölgeye** uzatır: **"N bar ileri"** (0-60, varsayılan 20). **Sola uzat** çizgiyi grafiğin başına kadar uzatır. Gelecek bölgenin zamanları hafta sonu (günlük) ve seans dışı (gün içi, 10:00-18:00) atlanarak üretilir; resmî tatiller bilinmez (yaklaşık). Grafik ölçeği, yalnızca gelecek uzatan çizgi varken sağa doğru genişler; çizgiler fiyat ölçeğini bozmaz. Gelecek bölgeye tıklanıp nokta konamaz. Çizgi mum sırası uzayında doğrusaldır.

**Seçili çizgiyi düzenleme:** çizgi seçiliyken (grafikten ya da listeden) renk, kalınlık, tip, uzatma ve ileri alanlarını değiştirmek **o çizgiyi günceller** ve kaydeder; çizgi seçili değilken bu kontroller yeni çizilecek çizgilerin varsayılanını belirler. Kayıt biçimi: `{id, a:{t,p}, b:{t,p}, renk, w, s, uzat, ileri, sola}` (`w` kalınlık 1-3, `s` stil 0 düz / 1 noktalı / 2 kesik).

**Ayar:** `gosterge_ayar.json` → `trend`: `goster`, `renk`, `kalinlik` (1-3, varsayılan 1), `uzat` (varsayılan açık), `ileri` (0-60, varsayılan 20), `sola` (varsayılan kapalı); kenar çubuğundaki panelde kalınlık, ileri uzatma ve renk. v1.15 tarihli ayar dosyaları (yalnızca `goster`, `renk`) eksik alanları varsayılandan tamamlayarak çalışır. Araç çubuğu iki satırdır (62 px; `toplam_h` +62).

**Kod değişiklikleri:** `analiz.py`: `GOSTERGE_VARSAYILAN["trend"]` yeni alanlar, `GOSTERGE_SINIR` (kalınlık, ileri), `grafik_verisi` trend alanına kalınlık/uzat/ileri/sola, araç çubuğu yüksekliği 62. `app.py`: trend aracı JavaScript'i yeniden yazıldı (iki satırlı çubuk, kontroller, gelecek zamanlar, liste, açık silme onayı, işaretleyiciler, `fit()` gelecek bölgeyi hesaba katar), ayar paneli satırı, `APP_SURUM = "1.16"`. `uyari.py`, `aday.py`: yalnızca sürüm etiketi.

**Test (bu ortamda; gerçek tarayıcı, Streamlit ve Lightweight Charts YOK):** Node + sahte grafik: trend etkileşimi **67 kontrol** (varsayılanlar; eski kayıtların tamamlanması; son mumun ötesine uzatma ve gelecek noktaların sayısı/sırası; günlükte hafta sonu, gün içinde seans dışı atlama; çizim akışı ve kontrol değerlerinin çizgiye yansıması; 1/2/3 px ve kesik/noktalı; sola uzatma; seçili çizginin sonradan değiştirilmesi ve ölçeğin gelecek uzatmasına göre genişleyip daralması; grafikten seçme (yakın, eşik içi, uzak, `hoveredSeries`, mum serisi), tanılama mesajı; liste ile seçme; Son çizgiyi sil / Seçili / Tümünü sil → Evet / Vazgeç akışı ve zamanlayıcı kurulmaması; mıknatıs, aynı muma ve gelecek bölgeye tık, ESC; depo sorunları, 30 çizgi sınırı, başka zaman dilimi, ters sıra, dikey, aralık dışı; araç kapalı/kodsuz). Önceki grafik senaryoları 21 senaryo / 401 kontrol; Python ayar ve grafik verisi 12/12; panel (35 kutu) 10/10; v1.13 ile v1.16 aynı sahte verilerle **410 çıktı anahtarı birebir aynı**.
**Sınanmadı:** gerçek tarayıcıda grafikten tıklayarak seçmenin neden çalışmadığı **bilinmiyor** (sahte ortamda çalışıyordu); ipucu satırındaki mesafe bunu açıklamak için eklendi. Ayrıca gerçek Lightweight Charts 4.2.0'da `hoveredSeries` ve işaretleyici (`setMarkers`) davranışı, gelecek bölgede çizginin görünümü, `localStorage` kalıcılığı (F5 sonrası çizgilerin kalması), dokunmatik ekran.

## v1.15'te değişenler: grafikte tıklayarak trend çizgisi (04.12.2026)

*(v1.16'da seçme, silme, kalınlık ve uzatma davranışları değişti: "Tümünü sil" artık zamanlayıcısız Evet/Vazgeç düğmeleri kullanır, seçili çizgi kalınlaşmaz, "sağa uzat" son mumun ötesine geçer, kalınlık/tip seçilebilir. Aşağıdaki kullanım metni v1.15'e aittir; güncel hali "v1.16'da değişenler" bölümündedir. Kayıt yeri (tarayıcı `localStorage`) ve sınırları aynı kaldı.)*

**İstek:** yalnızca trend çizgisi çizebilen bir araç (başka çizim aracı yok); yöntem olarak "grafikte tıklayarak (iki nokta)" seçildi.

**Kullanım:** Grafiğin üstünde araç çubuğu: **✏️ Trend çizgisi** (çizim kipi), renk kutusu, **☑ Sağa uzat**, **🗑 Seçili**, **Tümünü sil**, ipucu satırı. Çizmek için ✏️'ye bas, fiyat bölmesinde iki farklı muma tıkla. Tık, mumun tepesine/dibine 10 px yaklaşınca oraya **yapışır** (mıknatıs); ikinci nokta için fareyi gezdirince kesik gri **önizleme** görünür. Çizgi bitince kip kapanır, çizgi seçili olur (kalın). **ESC** bekleyen noktayı iptal eder. Kip kapalıyken çizgiye 8 px yakın tıklayınca çizgi seçilir (🗑 ile silinir), boşluğa tıklayınca seçim kalkar. **Tümünü sil** iki tıklıktır (ilkinde "Emin misin?", 3 sn içinde tekrar tıklanmazsa vazgeçilir). Hisse başına en çok 30 çizgi.

**Kayıt (önemli):** Çizgiler **tarayıcının `localStorage`'ında** `bist_trend_<HİSSE>` anahtarıyla saklanır; sunucuya ya da dosyaya yazılmaz. Sonuçları: aynı tarayıcıda sayfa yenilense ya da uygulama yeniden başlatılsa da kalır; **başka tarayıcıda/bilgisayarda görünmez**, tarayıcı verisi silinirse gider, **bot ve Telegram göremez**. Çizgi zaman+fiyat noktalarıyla saklanır ve mum sırası uzayında çizilir; bu yüzden aynı hissenin 5 dk / 1 saat / günlük grafiğinde ortak görünür (başka zaman diliminde noktalar en yakın muma oturur). Tarayıcı `localStorage`'a izin vermezse araç çubuğunda uyarı çıkar ve çizgiler yalnızca o açılışta kalır. Çizgiler fiyat ölçeğini bozmaz (grafik ölçeğine katılmaz).

**Ayar:** `gosterge_ayar.json` → `trend` {`goster`, `renk`}; kenar çubuğunda "Trend çizgisi aracı (elle çizilen)": açık/kapalı ve yeni çizginin varsayılan rengi. Kapalıyken araç çubuğu çıkmaz (kayıtlı çizgiler silinmez, yalnızca görünmez). v1.14 tarihli ayar dosyaları (trend bölümü yok) olduğu gibi çalışır.

**Kod değişiklikleri:** `analiz.py`: `GOSTERGE_VARSAYILAN["trend"]`, `grafik_verisi(..., kod=None)` artık `veri["trend"]` döndürür (hisse kodu `[A-Za-z0-9._-]` ile temizlenir, en çok 20 karakter; kod yoksa ya da tek mumluk veride araç çıkmaz), araç çubuğu açıkken `toplam_h` +32. `app.py`: `HTML_SABLON`'a araç çubuğu ve çizim mantığı (indeks uzayında doğrusal çizgi, mıknatıs, önizleme, seçme, silme, `localStorage` yükle/kaydet), `tv_grafik_ciz(..., kod=None)`, iki çağrı noktası `kod=secili_hisse`, ayar paneli satırı, grafik altı not, `APP_SURUM = "1.15"`. `uyari.py` ve `aday.py`: yalnızca sürüm etiketi. Çizgiler kurallara, Telegram'a ve aday taramasına **girmez** (yalnızca görsel).

**Test (bu ortamda; gerçek tarayıcı, gerçek Streamlit ve gerçek Lightweight Charts YOK):**
- **Etkileşim (Node + sahte grafik, 44 kontrol):** araç çubuğu ve ilk durum; kayıtlı çizgilerin yüklenmesi (geçersiz kayıtlar elenir), eğim ve noktaların doğruluğu, sağa uzatma açık/kapalı; çizim akışı (iki tık, önizleme, kayıt, kip kapanışı, renk/uzatma ayarının yeni çizgiye yansıması); mıknatıs (tepeye/dibe yapışma, uzakta yapışmama); aynı muma ikinci tık reddi; ESC; seçme ve silme; "Tümünü sil" iki aşamalı ve zamanaşımı; `localStorage` erişilemez / yazma hatası (kota) / bozuk JSON / dizi olmayan kayıt; 30 çizgi sınırı; başka zaman dilimine ait (mumlara oturmayan) zamanlar, ters sıralı noktalar, aynı muma düşen noktalar, veri aralığı dışındaki çizgi; araç kapalıyken ve kod yokken hiçbir şeyin çıkmaması. **Bulunan ve düzeltilen hata:** kayıt başarısız olunca uyarı hemen ardından silinip kullanıcı görmüyordu; sıralama düzeltildi.
- **Önceki grafik senaryoları (21 senaryo, 401 kontrol)** yeni şablonla yeniden geçti. Python tarafı (hisse kodu temizliği, ayardan kapama, renk, eski ayar dosyası) 9/9; ayar paneli (33 kutu) 10/10.
- **Eski/yeni karşılaştırma:** v1.13 ile v1.15 aynı sahte verilerle çalıştırıldı; varsayılan ayarda 410 çıktı anahtarı (sinyal, backtest, plan, metinler, `/aday`) birebir aynı.
- **Sınanmadı:** Streamlit'in iframe'inde `localStorage`'a gerçekten erişilip erişilemediği ve **sayfa yenilenince çizgilerin kalıp kalmadığı** (en önemli açık nokta), gerçek Lightweight Charts 4.2.0'da tıklama ve koordinat davranışı, dokunmatik ekran, farklı tarayıcılar.

## v1.14'te değişenler: gösterge ayar sistemi, SMA14/SMA50, tek tek aç/kapat ve renk (04.12.2026)

**İstek:** iki aritmetik ortalama (SMA14 ve SMA50) eklensin; Bollinger uzunluk 20 / çarpan 2 (zaten böyleydi); EMA50 kalsın, dokunulmasın; göstergelerin uzunluk ve diğer ayarlarını kullanıcı değiştirebilsin; her gösterge tek tek kapatılabilsin ve rengi değiştirilebilsin (grafik karışmasın).

**Kararlar:** EMA12 ve EMA50 kuralları aynen kaldı. SMA14/SMA50 **yalnızca grafik çizgisi**dir; AL/SAT kurallarına, Telegram mesajlarına ve aday taramasına girmez. EMA50 ile SMA50'nin benzerliğini ölçen `ma_karsilastir.py` hazırlanmıştı, karar "EMA50 kalsın" olduğu için çalıştırılmadı (silinebilir). Sahte veride EMA50/SMA50 trend yönü uyumu ~%94 çıkmıştı; ikisi aynı değildir.

**Yeni ayar dosyası `gosterge_ayar.json`** (`analiz.py`'nin yanında; ilk "Kaydet"te oluşur, yoksa varsayılanlar kullanılır, bozuksa uyarı + varsayılan, program kapanmaz). Bölümler: `bollinger` (n, k, renk_ust/orta/alt), `ema_kisa`, `ema_uzun`, `sma_kisa`, `sma_uzun`, `vwap`, `hacim`, `cci` (n, esik, renk), `rsi`, `momentum`; her birinde `goster` (açık/kapalı). Varsayılanlar v1.13 sabitleriyle aynıdır: Bollinger 20/2, EMA 12/50, CCI 20/125, RSI 14, Momentum 10; yeni: SMA 14/50. İzin verilen aralıklar `analiz.GOSTERGE_SINIR`'da; kısa ortalama uzun olandan küçük olmalı (aksi halde Kaydet reddeder, hiçbir şey yazılmaz).

**Hangi ayar neyi etkiler (önemli):**
- **"Görünür" kutusu yalnızca GRAFİKTEN gizler.** Kapalı EMA/Bollinger/CCI/RSI kurallarda yine kullanılır.
- **Uzunluk/eşik** (Bollinger n/k, EMA12/EMA50 n, CCI n/eşik, RSI n) grafiğe **ve kurallara** uygulanır: `gunluk_sinyal`, `gunluk_backtest`, `piyasa_nabzi`, `uyari.seviyeler`, Telegram açıklamaları, gün içi EMA altı alarmı, aday taraması (hedef = Bollinger orta bandı), Araştırma sekmesi. Bot dosya değişimini bir sonraki çağrıda kendisi görür; yeniden başlatmak gerekmez.
- **Yalnızca grafik:** SMA14/SMA50 (uzunluk, renk), VWAP, hacim, Momentum uzunluğu ve tüm renkler. `plan_grafik_ciz` (sade plan grafiği) bu ayarlardan etkilenmez.
- Mesajlardaki sabit "EMA50", "EMA12", "CCI −125/+125" yazıları artık ayardan gelir (`A.ema_adi()`, `A.cci_esik()`); varsayılanda metinler v1.13 ile aynıdır. Türkçe ekler (EMA50'nin, EMA12'ye) sayıya göre ayarlanmaz: ayarlanan sayıda dilbilgisi küçük hata yapabilir (örn. EMA10'ye yerine EMA10'a).
- Araştırma sekmesindeki sabit karşılaştırma etiketleri ("CCI −100/−125 üstüne dönüş", "RSI 30 üstüne dönüş", "Üçlü: iğne + RSI≤35 + CCI≤−100") bilinçli olarak sabit kaldı; ancak RSI/CCI **uzunluğu** değişirse bu sınamaların hesabı da değişir. Hesabı etkileyen ayar değişince uygulama önbelleği (`st.cache_data`) ve botun araştırma önbelleği temizlenir; yalnızca görünüm (renk, SMA, VWAP, hacim, Momentum, aç/kapa) değişirse temizlenmez.

**Kod değişiklikleri:**
- `analiz.py`: `gosterge_dogrula`, `gosterge_yukle`, `gosterge_ayar` (dosya değişimini otomatik görür), `gosterge_hatalari`, `gosterge_kaydet` (atomik yazı), `gosterge_hesap_imzasi`, `cci_esik`, `ema_n`, `ema_adi`, `grafik_verisi` (saf pandas; grafik JSON'u üretir, test edilebilir); `bollinger/cci/rsi` uzunluğu verilmezse ayardan okur; `gunluk_sinyal` ve `gunluk_backtest` `esik=None` (ayardan); `piyasa_nabzi` uzun EMA'yı ayardan alır. `CCI_ESIK` sabiti yalnızca geriye dönük uyum için kaldı.
- `uyari.py`: `seviyeler`, `izlenen_detay`, `elde_detay`, gün içi EMA alarmı ayardan okur; `dip_durumu` önbelleği hesap ayarı değişince temizlenir.
- `app.py`: `HTML_SABLON` yeniden yazıldı (bölmeler dinamik: kapalı bölme hiç oluşturulmaz, zaman ekseni her zaman son açık bölmededir, iframe yüksekliği `toplam_h`); `tv_grafik_ciz` `A.grafik_verisi`yi çizer; kenar çubuğunda **"📈 Gösterge Ayarları"** (`gosterge_ayar_paneli`, `GOSTERGE_PANEL`; form: 💾 Kaydet / ↩️ Varsayılan); başlık altı notları ve captionlar ayara göre. Üst etiketler SMA/EMA adını uzunlukla yazar (örn. "SMA14", "EMA100"); yazı renkleri çizgi renginin %25 koyulaştırılmışıdır (açık renkler okunsun diye). VWAP üst etikette gösterilmez (v1.13'teki gibi).
- `aday.py`: yalnızca sürüm etiketi.

**Nasıl kullanılır:** kenar çubuğu → **Gösterge Ayarları** → "Göstergeleri aç/kapat, uzunluk ve renk" → istediğin kutuları/sayıları/renkleri değiştir → **Kaydet**. Eski haline dönmek için **Varsayılan**. Ayarlar tüm hisse ve grafiklerde geçerlidir.

**Test (bu ortamda; gerçek Yahoo, gerçek Streamlit ve gerçek Lightweight Charts YOK):**
- **Eski/yeni karşılaştırması:** v1.13 ve v1.14 kodu aynı sahte verilerle (100 hisse, sinyalin AL/SAT/İZLE/ASIRI_ALIM/TREND/YOK hepsini üreten dağılım) çalıştırıldı; varsayılan ayarda `gunluk_sinyal`, `gunluk_backtest`, `seviyeler`, `alim_plani`, `piyasa_nabzi`, Bollinger/CCI/RSI serileri, 100'ü aşkın hisse metni, `/durum`, `/portfoy`, `/liste`, `/yardim` ve `/aday` çıktısı (saat damgası hariç) **birebir aynı** çıktı (410 anahtar). Gün içi "EMA50 altına indi" mesajı da birebir aynı.
- **Ayarlı çalışma:** BB 14/2.5, EMA 20/100, CCI 30/eşik 100, RSI 21 ile değerler pandas hesabıyla uyuştu; hiçbir mesajda "EMA50", "EMA12", "±125" kalmadı; EMA100 etiketi ve eşik 100 metinlere yansıdı.
- **Ayar katmanı:** doğrulama (sınır dışı, yazı, bool, ondalık tam sayı, geçersiz renk, yanlış bölüm tipi), kısa ≥ uzun reddi (diske yazılmaz), bozuk JSON ve okunamayan bayt dizisi, kısmi dosya, dışarıdan düzenlemenin görülmesi, hesap imzası, araştırma önbelleğinin yalnızca hesap ayarı değişince temizlenmesi (18/18 + 3/3).
- **Grafik JS (Node + sahte Lightweight Charts):** 19 senaryo, 361 kontrol: hepsi açık; her gösterge tek tek kapalı; hepsi kapalı; yalnız çizgiler/yalnız bölmeler kapalı; yalnız RSI açık; özel uzunluk ve renk; canlı mum; kısa veri; imleç senkronu. Bölme sayısı, çizgi sayısı, etiketler, zaman ekseninin yalnız son bölmede olması ve yükseklik toplamı doğrulandı.
- **Kenar çubuğu paneli (sahte `st`):** 31 kutu, benzersiz anahtarlar, tür/aralık uyumu; kaydet, reddet, varsayılan, bozuk dosya onarımı (10/10).
- **Sınanmadı:** gerçek Streamlit'te panelin görünümü/davranışı (form, `st.rerun`, sayfa yenilenince kutu değerleri), gerçek grafik kütüphanesinde renklerin ve yerleşimin görünümü, uzun süre çalışan botla ayar değişimi, Windows'ta eşzamanlı dosya yazma.

## v1.13'te değişenler: asgari kazanç/risk filtresi ve dış öneri değerlendirmesi (03.12.2026)

**İstek:** Başka bir yapay zekânın kod eleştirisini incele, işe yarayanı uygula.

**Uygulanan:** `aday.py` → `_degerlendir`: `MIN_KR = 1.2`. Kazanç/risk = (hedef − fiyat) / (fiyat − stop). Altındaysa "kazanç/risk düşük (x < 1,2): hedef stopa göre çok yakın" sebebiyle elenir; simülasyon bu eşikten önce çalışmaz (hız kazancı). Bu zaten "Yapılacaklar"da duruyordu (örn. ≥ 1,5); 1,2 ilk, ölçülü eşik olarak seçildi, `aday.py` başındaki sabitten değişir. Hedef Bollinger orta bandı olduğu için 1,5 çok sayıda adayı eleyebilir: birkaç hafta `Elenenler` listesine bakıp ayarlayın.

**Değerlendirme (öneri → karar):**

| Öneri | Karar | Gerekçe |
| --- | --- | --- |
| Gün içi EMA50 uyarısına %1-1,5 marj / saat filtresi | Uygulanmadı | v1.12'de bilerek anında uyarı istendi (TUPRS 11:45 örneği); uyarı emir değil bilgi, günde bir kez. Çok sahte alarm gelirse marj eklenir (v1.13+ adayı) |
| Trend içi geri çekilme sinyalinin geçmiş testi yok | Doğru, ertelendi | Zaten biliniyor ve aday mesajında 🟡 ile uyarılıyor; `gunluk_backtest` değişikliği büyük ve sınama gerektirir (sıradaki hedef) |
| Aday için asgari kazanç/risk | **Uygulandı** | Yukarıda |
| `uyari_ayar.json` eksik anahtarlar | Geçersiz | Dosya bu çalışmaya yüklenmedi; `ayar_yukle` eksik anahtarlara varsayılan (18:30/18:45) koyar, kod hatasız çalışır |
| Günlük AL sinyaline hacim ≥ 1,1-1,2× ortalama | Ertelendi | Kuralı değiştirir; önce geçmiş testte ölçülmeli (şimdiki havuz sonuçlarını bozar) |
| Kademeli kâr alma | Gereksiz | Plan metninde kademe ve KÂR AL (yarısını sat, stop'u maliyete çek) zaten var; otomatik ölçüm "Yapılacaklar"da |
| `STOP_ESIK` %1 → %2 | Reddedildi | Eşik fiyat hareketi değil, önerilen stop'un mevcut stop'tan ne kadar yukarı çıktığıdır; %2 iz süren stop bildirimlerini gereksiz geciktirir |
| Yahoo 15 dk gecikme | Zaten bilinen | Bilinen sınırlarda ve her mesajda yazılı |

**Kopyalanacak:** `aday.py` (asıl değişiklik), `uyari.py`, `app.py` (yalnızca sürüm), `proje_durum.md`. `analiz.py` değişmedi. Sonra `Uyari_Baslat.bat`'ı yeniden başlatın.

**Test:** dört dosya derleniyor. **Filtre mantığı çalıştırılarak denenmedi** (gerçek Yahoo ve Telegram yok). İlk `python uyari.py --aday` çıktısında yeni elenme sebebine ve aday sayısına bakın.

## v1.12'de değişenler: gün içi uyarılar (03.12.2026)

**İstek:** TUPRS'ta uygulamadaki canlı ORB planı (stop 349,50) ile Portföy tablosundaki stop (321,00) farklıydı; bot 11:45'te EMA50 altı çıkış/stop uyarısı vermeli, elde tutulan hisselere de canlı giriş koşulları için uyarı vermeliydi.

**Tespit (iki stop iki ayrı şeydir, hata değil):** *Canlı ORB stop'u* = 10:00-10:15 aralığının orta noktası; yeni bir gün içi kırılım girişi içindir (örn. giriş 351,75 / stop 349,50) ve 17:40'ta kapanır. *Portföy stop'u* = sizin girdiğiniz stop, boşsa önceki 5 günün dibi (321,00); elde tutulan çok günlük pozisyon içindir. ORB stop'unu portföye uygulamak yanlış olur: 336,25'ten alınmış pozisyonun stop'u 349,50 olamaz (alış fiyatının üstünde, giriş anında kırılmış sayılır). Bu yüzden ikisi ayrı tutuldu; Portföy sütunu "Günlük stop" olarak yeniden adlandırıldı.

- **EMA50 altı uyarısı:** günlük mumun canlı son fiyatı bugün EMA50'nin altına indiyse (dün üstündeydi) hemen bildirir: fiyat, EMA50, K/Z, günlük stop (kırıldıysa belirtir). Günde hisse başına bir kez. Eskiden bu ancak 11:00/14:00/18:20 kontrollerinde ve karar durumu değişince gelirdi.
- **ORB giriş uyarısı (elde tutulan hisseler):** `orb_plan` uygulamadaki kritik koşulları aynen uygular (OR tavan kırılımı, VWAP üstü, kovalama ≤ 0.5R, saat ≤ 14:00, günlük SAT yok, RVOL ≥ 1.2); son TAMAMLANMIŞ 5 dk mumu kullanır. Lot, risk ve ağırlık sınırlarına göre; elde tutulan değer ağırlıktan düşülür. Günde hisse başına bir kez. Varsayılan ayarlar (stop OR orta, hedef 1.5R, RVOL 1.2, son giriş 14:00) sabittir; uygulamadaki kaydırıcılar bota yansımaz.
- **ORB stop uyarısı:** ORB girişi bildirilmişse, 5 dk kapanışı ORB stop'una inince bir kez bildirir.
- Durum `uyari_durum.json` → `orb` anahtarında (günlük; eski günler silinir). Çalışma `uyari.py` açıkken, hafta içi 10:20-17:50, `ORB_ARA` = 300 sn.
- **Yapılmayanlar:** izleme listesi ve BIST 100 için gün içi ORB uyarısı yok (yalnızca elde tutulanlar); ORB girişini gerçekten yapıp yapmadığınızı bot bilmez.
- **Kopyalanacak:** `uyari.py` (asıl değişiklik), `app.py` (sütun adı, sürüm), `aday.py` (yalnızca sürüm), `proje_durum.md`. `analiz.py` değişmedi. Sonra `Uyari_Baslat.bat`'ı yeniden başlatın.

**Test:** sentetik 5 dk ve günlük veriyle (sahte Telegram): EMA50 altı mesajı, kırılımda ORB giriş mesajı (lot, stop, hedef), stop kırılımında ORB STOP mesajı, aynı gün tekrar gönderilmemesi, kovalama/kırılım yok durumunda sessizlik. Dosyalar derleniyor. **Gerçek Yahoo 5 dk verisi, gerçek Telegram ve Streamlit arayüzü denenmedi.**

## v1.11'de değişenler: Türkçe sayı biçimi, alış fiyatları ve alış maliyeti (30.11.2026)

**İstek:** (1) Tutarlarda binlik ayıracı nokta, ondalık virgül olsun (örn. 2.244,78), tutarlar iki ondalıklı. (2) Tabloda "Ort. maliyet"in önüne alış rakamları ve alış maliyeti eklensin.

- **Sayı biçimi (yalnızca Portföy ana tablosu):** `tr_sayi` yardımcısı. Tutarlar (Alış maliyeti, Ort. maliyet, Güncel, Değer, K/Z TL, Stop) 2 ondalık, binlik nokta, ondalık virgül; yüzdeler virgüllü (Bugün %: işaretli 2 ondalık, K/Z %: işaretli 1 ondalık, Ağırlık %: 1 ondalık). Değer ve K/Z (TL) artık yuvarlanmadan iki ondalıkla tutulur (önceden tam sayıya yuvarlanıyordu).
- **Sütun sırası:** Hisse, Lot, **Alış fiyatları**, **Alış maliyeti (TL)**, Ort. maliyet, Güncel, Bugün (%), Fiyat kaynağı, Değer (TL), K/Z (TL), K/Z (%), Ağırlık (%), Stop, Uyarı. v1.10'daki "Maliyet (TL)" sütunu "Alış maliyeti (TL)" adıyla "Ort. maliyet"in soluna taşındı.
- **Alış fiyatları:** açık pozisyonun alışları `5 @ 354,00 · 2 @ 335,50` biçiminde (lot @ fiyat). Pozisyon tamamen kapanıp yeniden açılmışsa yalnızca **son açılıştan sonraki** alışlar listelenir. **Kısmi satış yapılmışsa** satır sonuna `*` konur ve tablonun altına açıklama gelir: ağırlıklı ortalama yönteminde hangi alışın satıldığı belli olmadığı için liste o dönemin tüm alışlarını gösterir (kalan lot sayısı "Lot" sütunundadır).
- **Değişmeyenler:** üstteki beş özet kutusu (Yatırımdaki maliyet, Güncel değer, ...), "Hisse bazında özet" tablosu, hisse kartları ve işlem geçmişi eski biçimde kalır (`3,788 TL` gibi). Telegram mesajları da (`tl()` zaten Türkçe biçimli) değişmedi.
- **Kopyalanacak:** `app.py` (asıl değişiklik), numara tutarlılığı için `uyari.py`, `aday.py`, `proje_durum.md`. `analiz.py` değişmedi.

**Test:** `tr_sayi` ve `alış listesi` fonksiyonları uygulamadaki gerçek koddan çıkarılıp denendi (2.244,78; −109,40; −4,5; 1.234.567,89; iki alış; kapanıp yeniden açılan pozisyon; kısmi satış `*`); tablo biçimi pandas ile sınandı (fiyatsız satır "-" gösteriyor). `app.py` derleniyor. **Streamlit arayüzünde denenmedi.**

## v1.10'da değişenler: Portföy tablosunda Maliyet (TL) (30.11.2026)

**İstek:** Portföy tablosunda ortalama maliyet ve güncel fiyat var; alış rakamları da görünsün.

- **Yeni sütun "Maliyet (TL)":** her açık hissenin toplam alış tutarı (ağırlıklı ortalama yöntemiyle kalan lotların maliyeti, **alış komisyonu dahil**). "Maliyet (TL) ÷ Lot = Ort. maliyet". Örnek: ASELS 7 lot, ort. 348,89 → Maliyet ≈ 2.442 TL; yanındaki "Değer (TL)" güncel fiyatla aynı lotun değeridir, aradaki fark K/Z'ye yansır. Sütunlar: ... Fiyat kaynağı, **Maliyet (TL)**, Değer (TL), K/Z (TL), ...
- **Yapılmayanlar:** tek tek alış fiyatları ve tarihleri ana tabloya konmadı: ağırlıklı ortalama yönteminde kısmi satıştan sonra hangi alış lotlarının "kaldığı" tanımsızdır, listelemek yanıltıcı olurdu. Her alışın lot, fiyat ve tarihi hisse kartındaki ("📂 Hisselerim") işlem tablosunda ve "İşlem geçmişi"nde görünür.
- **Kopyalanacak:** `app.py` (asıl değişiklik), numara tutarlılığı için `uyari.py`, `aday.py`, `proje_durum.md`. `analiz.py` değişmedi.

**Test:** `app.py` derleniyor, sütunun biçim metni pandas ile denendi. **Streamlit arayüzünde denenmedi.**

## v1.9'da değişenler: Portföy tablosunda renkler ve oklar (30.11.2026)

**İstek:** Portföy tablosunda kâr ve kâr yüzdeleri yeşil, zarar ve zarar yüzdeleri kırmızı olsun; artan hissenin yanında yeşil yukarı ok, azalanın yanında kırmızı aşağı ok olsun.

- **Renkler:** Portföy sekmesindeki ana tablo (Hisse, Lot, Ort. maliyet, Güncel, ...) artık pandas `Styler` ile çizilir. **K/Z (TL)**, **K/Z (%)** ve yeni **Bugün (%)** sütunlarında pozitif değer yeşil (#16a34a), negatif kırmızı (#dc2626), sıfır ve boş (fiyatı alınamayan) renksiz. Sayı biçimi korundu: fiyatlar 2 ondalık, K/Z ve Bugün işaretli (+/−).
- **Oklar ve "artan/azalan" tanımı:** Okun yönü **bugünkü değişime** göredir: güncel fiyat, bir önceki günlük kapanışa göre yüksekse hisse adının başında yeşil **▲**, düşükse kırmızı **▼**, aynıysa ya da veri yoksa ok yok. Maliyete göre değil (maliyete göre kâr/zarar zaten K/Z sütunlarının rengidir). Yeni **"Bugün (%)"** sütunu "Güncel"in yanında bu değişimi gösterir. Elle fiyat girdiyseniz değişim, elle girilen fiyat ile bir önceki kapanış arasındadır. Piyasa kapalıyken (hafta sonu/tatil) son seansın değişimi görünür.
- **Hata düzeltmesi:** Üstteki "Gerçekleşmemiş K/Z" kutusunun altındaki yüzde `%-1.8` biçiminde yazıldığı için Streamlit onu pozitif sayıp zararı **yeşil yukarı okla** gösteriyordu. Biçim `-1.8%` oldu: zarar artık kırmızı aşağı ok.
- **Değişmeyenler:** "Hisse bazında özet" tablosu, hisse kartları ve işlem geçmişi tabloları aynı kalır (renk eklenmedi). "Gerçekleşen K/Z" ve "Toplam K/Z" kutularında ok yok. Telegram mesajları değişmedi.
- Tablodaki "Hisse" hücresi artık "▼ ASELS" gibi ok içeren metindir; yalnızca ekranda öyledir, portföy dosyasına ya da hesaba yansımaz.
- **Sürüm satırları:** `uyari.py` ve `aday.py` yalnızca başlık numarası v1.9 oldu (kural gereği); işlevleri v1.8 ile aynı. Kopyalanacak: `app.py` (asıl değişiklik), numara tutarlılığı için `uyari.py`, `aday.py`, `proje_durum.md`. `analiz.py` değişmedi.

**Test:** Tablo biçimlendirmesi pandas 3.0.5 ile sınandı: örnek 3 satırda (düşen+zararda, yükselen+kârda, fiyatsız) doğru hücreler yeşil/kırmızı, fiyatsız satır renksiz ve "-" gösteriyor; biçim metinleri ve eski/yeni pandas yolu (`map`/`applymap`) kodda mevcut. `app.py` derleniyor. **Streamlit kurulu olmadığından gerçek arayüzde görünüm denenmedi** (koyu temada renklerin okunabilirliği dahil). İlk açılışta Portföy sekmesindeki tabloya bakın; hata ya da bozuk sayı biçimi görürseniz ekran görüntüsü paylaşın.

## v1.8'de değişenler: günlük özet, iz süren stop, işlem saati (28.11.2026)

**Hata düzeltmesi (v1.7'den):** `analiz.ayar_yukle` yalnızca `UYARI_AYAR_VARSAYILAN` içindeki anahtarları okur; v1.7'de eklenen `aday_saati` orada olmadığından dosyaya yazılsa da yok sayılıyor, tarama hep 18:30'da çalışıyordu. `UYARI_AYAR_VARSAYILAN`'a `"aday_saati": "18:30"` ve `"ozet_saati": "18:45"` eklendi; artık dosyadaki değer geçerli (`"kapali"` = o iş kapalı). Dosyayı elle düzenlersiniz; uygulama bu anahtarlara dokunmaz (`ayar_guncelle` diğer anahtarları korur).

**1) Günlük portföy özeti.** Hafta içi, **18:45'ten** sonra (`ozet_saati`) günde bir kez tek mesaj: toplam değer (kasanın %'si), **bugünkü değişim (TL ve %)**, gerçekleşmemiş K/Z (TL ve %), her pozisyon için fiyat, bugünkü %, lot, ort. maliyet, K/Z %, ağırlık, karar etiketi, stop ve önerilen stop; "dikkat gerektiren" pozisyonlar (ÇIK/BEKLE/KÂR AL/AZALT/İLAVE) listelenir. Sıra: kapanış kontrolü 18:20 → aday taraması 18:30 → özet 18:45. Aday taramasıyla aynı kurallar: günde bir kez, geç açılışta aynı gün hemen, 3 deneme (5 dk arayla) sonra tek uyarı, tatilde (son mum bugüne ait değil) ve açık pozisyon yokken sessiz. Elle: Telegram `/ozet`, ya da `python uyari.py --ozet-gonder` (tatilde de çalışır). Bugünkü değişim, her hissenin son iki günlük kapanışına göredir.

**2) İz süren stop bildirimi.** Elde tutulan hissede `pozisyon_karari`'nın hesapladığı **önerilen stop** (önceki 5 günün dibi ya da %5 üstü kârda maliyet), geçerli stop'un üstüne **fiyatın %1'inden fazla** çıkarsa "📈 İZ SÜREN STOP: stop'u X'e çekmeyi düşünün" bildirimi gelir. Aynı öneri tekrar bildirilmez; yalnızca öneri yukarı kaydıkça (önceki bildirilenden %1 fazla) yeniden gelir. ÇIK/BEKLE/VERİ YOK kararlarında gönderilmez. Durum anahtarı `stop:KOD` (`uyari_durum.json`); pozisyon ort. maliyeti değişince (yeni alış/satış, yeni pozisyon) sıfırlanır. `STOP_ESIK` = 0,01. **Önemli sınır:** Portföy sekmesine **kendi stop'unuzu girmediyseniz** bot varsayılan stop'u (önceki 5 günün dibi) kullanır; bu zaten hep güncel olduğundan öneri çıkmaz, yalnızca %5 üstü kârda maliyete çekme önerisi gelir. İz süren stop uyarısı asıl olarak **stop girmiş** pozisyonlar içindir. Botun yeni stop'a göre karar vermesi için uygulamada stop alanını da güncelleyin; Fiba'daki stop emrini siz değiştirirsiniz.

**3) İşlem saati (isteğe bağlı, yalnızca bilgi).** Portföy sekmesinde AL/SAT formlarına ve "İşlemi düzelt" formuna **Saat** alanı eklendi (`10:35`, `10.35`, `1035` kabul; boş bırakılabilir; geçersizse uyarı). `portfoy.json` işlemine `"saat": "10:35"` anahtarı eklenir (yoksa alan hiç yazılmaz; **eski kayıtlar olduğu gibi çalışır**). Saat **hesaba ve sıralamaya girmez** (K/Z, ortalama maliyet, işlem sırası `tarih, id` ile aynı; aynı gün alış-satış sırası kararsızlaşmasın diye bilinçli). Hisse kartındaki işlem tablosunda ve işlem geçmişinde "Saat" sütunu görünür. Telegram'da elde tutulan hissenin detayında **"Son alış: 10.11.2026 10:35"** satırı çıkar (saat girilmemişse yalnızca tarih). `analiz.py`: `saat_oku`.

**Değişen dosyalar:** `uyari.py` (özet, iz süren stop, `son_alislar`, `/ozet`, `--ozet-gonder`), `analiz.py` (`UYARI_AYAR_VARSAYILAN`, `saat_oku`), `app.py` (saat alanları, `APP_SURUM = "1.8"`), `aday.py` (yalnızca sürüm satırı), `proje_durum.md`. **Dört kod dosyasını birlikte kopyalayın** (`analiz.py` değişti; eski `analiz.py` ile yeni `uyari.py` birlikte çalışmaz). Sonra `Uyari_Baslat.bat`'ı yeniden başlatın.

**Test:** gerçek `analiz.py` ve sentetik fiyat verisiyle: saat_oku biçimleri; saat alanlı portföyün hesabının bozulmaması; ayar anahtarlarının artık okunması; özet metni ve "Son alış" satırı (saatli/saatsiz); iz süren stop (ilk bildirim, tekrar yok, %1 altı artış sessiz, büyük artış bildirilir, yeni pozisyonda sıfırlanma, stop zaten yukarıdayken sessiz, ÇIK kararında sessiz, `bildirimler()` entegrasyonu); özet zamanlaması (hafta sonu, saatten önce, günde bir kez, tatil, pozisyon yok, veri yok 3 deneme + uyarı, gönderim hatası, kapalı); `/ozet`; v1.7'nin 12 aday-zamanlama testi gerilemeden geçti. **Streamlit kurulu olmadığından `app.py`'deki yeni Saat alanları arayüzde denenmedi** (yalnızca derleniyor). **Gerçek Yahoo, gerçek Telegram ve gerçek `portfoy.json` ile denenmedi.**

## v1.7'de değişenler: otomatik günlük aday taraması (28.11.2026)

**İstek:** `/aday` her seferinde elle yazılmasın; bilgisayar hep açık olduğundan tarama kapanıştan sonra kendiliğinden yapılıp Telegram'a gönderilsin.

**Değişiklikler (yalnızca `uyari.py`; `aday.py` ve `analiz.py` mantığı aynı, `app.py` yalnızca `APP_SURUM = "1.7"`):**
- **Zamanlama:** hafta içi, saat **18:30'u** geçince ve o gün gönderilmediyse BIST 100 taranır, sonuç `🕕 GÜNLÜK KAPANIŞ TARAMASI (otomatik)` başlığıyla Telegram'a gider. 18:30, 18:20 kapanış kontrolünden sonra gelir (iki iş art arda ve çakışmadan çalışır). Saat `uyari_ayar.json` içindeki **`"aday_saati": "18:30"`** ile değişir (**v1.7'de bu ayar yok sayılıyordu, v1.8'de düzeltildi**); `"kapali"` yazılırsa otomatik tarama durur (`/aday` elle çalışmaya devam eder). Geçersiz değerde varsayılan kullanılır. Ayar dosyasını siz elle düzenlersiniz (yeniden başlatma gerekmez, ayar her turda okunur). 
- **Günde bir kez:** gönderilince `uyari_durum.json` → `aday_son` bugünün tarihini alır. Program 18:30'dan sonra (aynı gün içinde) açılırsa tarama hemen çalışır; ertesi güne kalmaz.
- **Başarısızlıkta:** veri gelmezse ya da mesaj gönderilemezse 5 dk arayla günde en çok 3 kez denenir; 3. denemede de olmazsa Telegram'a tek bir uyarı gider ("elle /aday deneyin"). Deneme sayısı `aday_deneme` altında saklanır.
- **Tatil:** son mum bugüne ait değilse (resmi tatil, Yahoo gecikmesi) mesaj gönderilmez, yalnızca konsola yazılır; v1.2'deki "tatilde bildirim üretilmez" kuralıyla aynı. Aday çıkmayan normal günlerde mesaj yine gelir ("Bugün filtrelerden geçen aday yok: beklemek de bir karardır").
- **Kayıt:** gönderilen ilk 5 aday (ya da "aday yok" satırı) `uyari_gecmis.csv`'ye `aday` türüyle yazılır; birkaç hafta sonra "aday çıktığı gün ne oldu" değerlendirmesi için veri toplar.
- **Elle deneme:** `python uyari.py --aday-gonder` taramayı hemen çalıştırıp Telegram'a gönderir ve çıkar (`🕕 ... (elle deneme)` başlığıyla). `--aday` hâlâ yalnızca ekrana yazar.
- **Başlangıç mesajı ve `/yardim`** otomatik taramadan söz eder; konsol "Otomatik aday taraması: hafta içi 18:30" yazar.
- **Tarama sırasında bot yaklaşık 1-3 dk başka komuta cevap vermez** (v1.5'teki sınırlama; zamanlanmış taramada da geçerli, "taranıyor" mesajı gönderilmez).
- Kopyalanacak dosyalar: `uyari.py`, `aday.py` (yalnızca sürüm satırı), `app.py` (yalnızca sürüm), `proje_durum.md`. `analiz.py` değişmedi. Değişiklikten sonra `Uyari_Baslat.bat` yeniden başlatılmalıdır.

**Test (sahte veri, `analiz` taklit modülüyle):** hafta sonu ve 18:30 öncesi sessiz; başarıda tek mesaj ve ikinci çağrıda tekrar yok; geç açılışta aynı gün çalışma; ertesi gün yeniden; bayat mumda sessiz ve tekrar denememe; veri yokken 3 deneme + tek uyarı; gönderim hatasında yeniden deneme; 300 sn deneme arası; `aday_saati` geçerli/`kapali`/bozuk değer; aday yokken mesaj; `aday_metni`'nin `aday_tara` ile aynı metni vermesi. **Gerçek Yahoo, gerçek Telegram ve gerçek `analiz.py` ile denenmedi.** İlk çalıştırmada: `python uyari.py --aday-gonder` ile deneyin, ertesi iş günü 18:30'da mesajın kendiliğinden gelip gelmediğine bakın.

## v1.6'da değişenler: aday taramasında elde tutulan hisseler (28.11.2026)

**İstek:** Elde tutulan hisseler de taransın; aday çıkarsa "ekleme yap" uyarısı gösterilsin. (v1.5'te elde tutulanlar taramadan hariçti.)

**Değişiklikler:**
- `aday.py` → `evren(ozel=None)`: elde tutulanlar artık hariç tutulmuyor (BIST 100 içindeyseler taranır). `tara(..., elde_fn=None)` yeni isteğe bağlı parametre: elde tutulan aday için pozisyon bilgisi üretir.
- `uyari.py` → `aday_metni`: `elde_fn` portföyden lot ve ortalama maliyeti alır, **`/durum`'daki aynı `pozisyon_karari` kuralını** çalıştırır (böylece `/aday` ile `/durum` birbiriyle çelişmez).
- **Aday bloğunda elde tutulan hisse:** başlıkta `[📦 ELİNİZDE]`; "Elinizde: N lot, ort. maliyet, K/Z %" satırı; karar `ILAVE` ise **➕ Ekleme düşünülebilir: en çok N lot** (risk ve tek hisse ağırlığı sınırına göre), değilse **⛔ Ekleme önerilmez: pozisyon kararınız «...»**. Örnek lot satırı (yeni pozisyon için) elde olanlarda gösterilmez; "Vazgeç" satırı "eklemeyin" der.
- **Kural (v1.2'den beri geçerli, değişmedi):** zarardaki (%3'ten fazla) ya da trend aşağıdaki pozisyona ekleme önerilmez (ortalama düşürme riski); bu yüzden elde tutulan bir hisse AL sinyali verse bile çoğu zaman ⛔ görürsünüz.
- Elde tutulan hisse de aynı süzgeçlerden geçer (hacim, hedef, simülasyonda beklenen R > 0, geçmişte kaybettirmemiş olma); geçemezse "Elenenler" listesinde sebebiyle görünür.
- `app.py`: yalnızca `APP_SURUM = "1.6"`. Kopyalanacak dosyalar: `aday.py`, `uyari.py`, `app.py`, `proje_durum.md` (`analiz.py` v1.5 ile aynı).

**Test (sahte veri):** 100 sahte hisse, 3'ü elde: elde olanlar taramada çağrıldı; adayda `ELİNİZDE` satırı çıktı; %6,5 kârda ama trend aşağıdaki pozisyonda ve %14 zarardaki pozisyonda ⛔ ekleme önerilmez göründü (kural gereği); `ILAVE` kararlı (➕, 25 lot) ve elde olmayan blok biçimi doğrudan çağrıyla sınandı; `/aday` komut yönlendirmesi çalıştı. **Gerçek portföy ve gerçek veriyle denenmedi.** Ekleme lotu `pozisyon_karari`'nın hesabıdır; gerçek `portfoy.json` ile ilk çalıştırmada rakamı Fiba ekranıyla kontrol edin.

## v1.5'te değişenler: BIST 100 aday taraması (28.11.2026)

**İstek:** `aday.py` (tarama, süzme, sıralama) yazılmıştı ama çalışması için gereken parçalar eksikti. Kullanıcı taramanın **yalnızca BIST 100**'ü incelemesini istedi.

**Durum tespiti (yüklenen dosyalardan):** `uyari.py` zaten `aday_metni`, `/aday` komutu, yardım satırı ve `--aday` seçeneğini içeriyordu; `app.py` zaten `APP_SURUM = "1.5"` idi. Eksik olan yalnızca `analiz.py` tarafıydı: `A.EVREN` ve `A.gunluk_simulasyon` yoktu (bu yüzden `aday.py` çalışmıyordu). Bu doküman v1.4 durumunda kalmıştı; bu sürümle güncellendi.

**Değişiklikler:**
- **`analiz.py` → `EVREN`:** BIST 100 bileşenleri (100 kod, tekrarsız). Kaynak: Borsa İstanbul'un 01.10.2026-31.12.2026 dönemi için duyurduğu liste (BIST 100'de 27 giriş/27 çıkış oldu); kodlar yatirimci.ai'nin 28.11.2026 tarihli XU100 dökümünden alındı ve haberlerdeki Ekim değişiklikleriyle yoklandı (DSTKF, KTLEV listede yok; TRMET, AGHOL, AHGAZ, CVKMD, CWENE, DOAS, ENERY, MAVI, TSKB var). **Resmî Borsa İstanbul dosyasıyla satır satır karşılaştırılmadı.** Liste her çeyrek değişir (sonraki: 01.01.2027). Güncellemek için `analiz.py` yerine klasöre **`evren.txt`** koyun (her satıra bir kod, `hisseler.txt` gibi `#` yorum); dosya varsa taranacak evren odur.
- **`analiz.py` → `gunluk_simulasyon(df, giris, stop, hedef, n_sim=10000, gun=15)`:** hissenin geçmiş günlük hareketlerinden (kapanış, yüksek, alçak; hepsi önceki kapanışa göre) rastgele çekerek işlemi en çok 15 gün oynatır; geçmişin ortalama eğilimi çıkarılır; stop ve hedef gün içi yüksek/alçakla kontrol edilir, aynı gün ikisi de görülürse stop sayılır; süre dolunca açık kalanlar kapanışla R'ye çevrilir. Döner: hedefe/stopa/açık yüzdesi ve beklenen R (maliyet düşülmüş). Sabit tohum: aynı veriyle aynı sonuç. ±%20 üstü günler (bölünme/bedelsiz düzeltme şüphesi) havuza alınmaz. Mevcut 5 dakikalık `simulasyon`'a dokunulmadı.
- **`aday.py` → `evren(acik, ozel=None)` (v1.6'da `evren(ozel=None)`):** yalnızca BIST 100 (ya da `evren.txt`), elde tutulanlar hariç. **İzleme listesi artık taramaya katılmaz** (önceki sürümde BIST evrenine eklenirdi; kullanıcı isteği üzerine kaldırıldı). v1.5'te elde tutulanlar da hariçti; v1.6'da taramaya alındı.
- **`/aday` akışı (değişmedi):** BIST 100'ü Yahoo günlük verisiyle tarar → AL sinyali verenleri süzer (hacim ≥ 5 milyon TL/gün, hedef fiyatın üstünde, lot çıkıyor, simülasyonda beklenen R > 0, hissede dip dönüşü geçmişte belirgin kaybettirmemiş, uzun geçmişte "uymuyor" değil) → puana göre en çok 5 adayı yazar; elenenleri sebepleriyle listeler. Seans sürerken çalıştırılırsa "bugünkü mum kapanmadı" uyarısı eklenir; kapanıştan (18:00) sonra çalıştırın. Mesaj 4096 karakteri aşarsa bloklar arasından bölünür.
- `app.py`: yalnızca `APP_SURUM = "1.5"` (zaten öyleydi). Arayüze aday taraması **eklenmedi** (yalnızca Telegram/konsol).
- `kaynak_karsilastir.py` ve `analiz.py`'deki `_isy_tarih` düzeltmesi (bir önceki bölümde anlatılan akşam çalışması) bu sürümde korunuyor.

**Sizin yapmanız gereken (v1.5; v1.6 için yukarıdaki bölüme bakın):**
1. `analiz.py`, `aday.py`, `uyari.py`, `app.py`, `proje_durum.md` dosyalarını `D:\trading\fibabanka` içindeki eskilerin üstüne kopyalayın.
2. Önce konsolda deneyin (Telegram'a göndermez): `python uyari.py --aday`. Sonra `Uyari_Baslat.bat` ile botu çalıştırıp Telegram'dan `/aday` yazın.
3. Çalışan `uyari.py` varsa kapatıp yeniden başlatın (eski kodu bellekte tutar). Aynı anda iki kopya çalıştırmayın.

**Test (sahte veriyle; bu ortamda ağ yok):** dört dosya derleniyor. `gunluk_simulasyon`: simetrik stop/hedefte (%3/%3, eğilimsiz rastgele yürüyüş) beklenen R ≈ -0,06 (yalnızca maliyet kadar negatif, beklenen davranış); geçersiz stop/hedef ve kısa veride `None`; sonuç tekrarlanabilir; yüzdeler 100'e tamamlanıyor. `/aday` uçtan uca: 100 sahte hisse, 2'sinde veri yok, 1'i elde (taranmadı), `XU100` risk çarpanı için okundu; sonuç metni, elenen listesi, "veri alınamayan" satırı, mesaj bölme ve `komut_isle("/aday")` yönlendirmesi çalıştı (~2 sn). Aday bloğunun biçimi için simülasyon ve geçmiş özeti **zorlanmış (sahte) değerlerle** bir kez çalıştırıldı; oradaki sayılar anlamsızdır. **Gerçek Yahoo verisiyle denenmedi:** ilk çalıştırmada bakılacaklar: tarama süresi (4 iş parçacığıyla ~100 hisse; Yahoo hız sınırına takılırsa "veri alınamadı" sayısı artar), kaç hissede AL sinyali çıktığı, elenme sebeplerinin makul olup olmadığı, `evren.txt`'siz çalışma.

## 28.11.2026 (v1.4 sonrası, v1.5'e dahil): İş Yatırım tarih hatası düzeltmesi ve veri kaynağı karşılaştırması

**Neden:** Yahoo gayriresmî ve bazen hata veriyor; alternatif kaynaklar (Bürküt, borsapy/tvDatafeed, İş Yatırım, istfin) araştırıldı. Kodda İş Yatırım bağlantısı zaten vardı ama gerçek veriyle hiç denenmemişti. Araştırma sekmesindeki **\"🔌 İş Yatırım veri kaynağını dene\"** düğmesiyle ilk gerçek test yapıldı (THYAO).

**Bulunan hata (`analiz.py`, `_isy_tarih`):** İş Yatırım tarihleri `GG-AA-YYYY` biçiminde geliyor, kod ise `dayfirst=False` ile ay-gün-yıl diye okuyordu. Günü 12 veya daha küçük olan her satırın gün ve ayı yer değiştiriyordu (yaklaşık her üç günden biri). Belirti: son tarih bugünden sonraya (2026-12-11) çıkıyordu, sıralama bozuluyor, `Open = önceki kapanış` yanlış güne bağlanıyor, High/Low/Open uyumsuz görünüyordu (örn. High < Open). Bu yüzden **düzeltmeden önce İş Yatırım verisiyle üretilmiş Araştırma sonuçları (gösterge uyumu, mevsimsellik) güvenilmezdi; yeniden bakılmalı.** Not: teşhis ekran görüntüsündeki desenden çıkarıldı; ham yanıt biçimi doğrudan görülmedi.

**Düzeltme:** `_isy_tarih` artık `GG-AA-YYYY` (ve `/` veya `.` ayraçlı) biçimini gün önce okur; ISO ve `/Date(...)/` biçimleri eskisi gibi. Düzeltilmiş dosyayla yapılan testte son tarih 2026-11-27 (son işlem günü) çıktı, son üç satır 25/26/27 Kasım sırasında ve fiyatlar mantıklı (27 Kasım kapanış 314; portföydeki THYAO satışı 313,50). 7455 gün, 1996-12-26 → 2026-11-27 (29,8 yıl).

**Hacim notu:** İş Yatırım `Volume` değeri lot değil büyük olasılıkla **TL cinsinden işlem tutarı** (THYAO için günlük ~8-9 milyar; lot olsa hisse sayısını aşardı). Yahoo ise lot verir. Şu an yalnızca Araştırma modu İş Yatırım verisini kullanıyor ve hacme bağlı hesabı yok, sorun çıkmıyor. İş Yatırım ana kaynak yapılırsa `aday.py` hacim filtresi (`Close × Volume`), RVOL ve VWAP için hacim birimi dönüştürülmeli (lot ≈ TL / kapanış, yaklaşık).

**Yeni dosya `kaynak_karsilastir.py`:** Bağımsız script (ayar dosyasına dokunmaz, anahtar istemez). Yahoo ve İş Yatırım için son ~250 işlem gününde kapanış farkı, eksik gün, eski/yeni yarı fark (bedelsiz/temettü düzeltmesi farkını yakalamak için), son mum tarihi ve hacim birimi karşılaştırması; sonuç ekrana ve `karsilastirma.csv`'ye yazılır. `python kaynak_karsilastir.py [KOD ...]`. Sahte veriyle sınandı; kullanıcı gerçek veriyle çalıştırdı, sonuçlar aşağıda. Bürküt eklenmedi (paketin kullanımı doğrulanmadan yazılmadı).

**Karşılaştırma sonucu (28.11.2026, kullanıcının bilgisayarında; THYAO, ASELS, TUPRS, KCHOL, SISE; son 250 işlem günü):**

| Hisse | Ort. kapanış farkı | En büyük fark | Eski yarı ort. | Yeni yarı ort. |
| --- | --- | --- | --- | --- |
| THYAO | %0,000 | %0,00 | %0,000 | %0,000 |
| ASELS | %0,129 | %0,13 | %0,132 | %0,127 |
| TUPRS | %2,727 | %5,97 | %4,263 | %1,190 |
| KCHOL | %1,196 | %3,74 | %2,393 | %0,000 |
| SISE | %0,634 | %1,30 | %1,268 | %0,000 |

- Son mum iki kaynakta da 27.11.2026; hiçbir hissede, iki yönde de eksik gün yok.
- **Hacim:** İş Yatırım `Volume` / (Yahoo lot × kapanış) oranı beş hissede de 1,00. İş Yatırım hacmi TL tutarıdır ve Yahoo ile tutarlıdır; lot ≈ TL / kapanış dönüşümü yeterli.
- **Fark deseni:** fark her hissede aynı yönde (İş Yatırım'ın eski fiyatları daha düşük) ve yakın günlerde sıfırlanıyor ya da sabit küçük kalıyor (ASELS'te tüm pencerede sabit %0,13, yani yakın zamanda küçük bir ex-tarih olabilir). Bu desen, İş Yatırım'ın geçmiş fiyatları **temettüye göre düzelttiği**, Yahoo `Close` (`auto_adjust=False`) değerlerinin ise gerçekte işlem gören fiyat olduğu varsayımıyla uyuşuyor. Bedelsiz düzeltmesi farkı olsaydı %50 civarı sıçrama çıkardı; en büyük fark %5,97. **Bu bir çıkarımdır, doğrulanmadı.** Teyit: `karsilastirma.csv`'de `fark_yuzde` sütunu merdiven biçiminde olmalı ve basamaklar hissenin temettü ex-tarihlerine denk gelmeli (örn. TUPRS).
- **Sonuç:** THYAO'da iki kaynak birebir aynı. Diğerlerinde fark yalnızca eski günlerde (TUPRS'ta yeni yarıda da %1,19: yakın tarihli bir ex-tarih). Canlı plan, stop, hedef, lot ve uyarılar gerçek işlem fiyatıyla çalışmalı (Yahoo, Fiba ekranıyla tutar; İş Yatırım'ın düzeltilmiş geçmişi ex-tarihine yakın günlerde gerçek fiyattan düşük kalır). Uzun geçmiş araştırması/backtest için İş Yatırım'ın düzeltilmiş serisi uygun görünüyor (sahte ex-temettü düşüşü yok). Bu yüzden **hibrit** düşünülüyor: güncel veri Yahoo (ya da Bürküt), uzun geçmiş İş Yatırım. Karar kullanıcıda.

**Karar durumu:** Veri kaynağı kararı bekliyor. Plan: karşılaştırma sonucuna göre İş Yatırım ve/veya Bürküt ana, Yahoo yedek; önbellekli, yedekli tek bir veri katmanı (`veri_fn` arayüzüne uyan) yazılacak. Yahoo çağrıları şu an yedi yerde: `app.py` 46-49, 102; `uyari.py` 228-229, 254-255 (ve `.info` çağrısı `app.py` 63). Bürküt ücretsiz anahtarı alındı (anahtar bu dosyada ve sohbette tutulmaz; ayrı ayar dosyasında saklanacak). Ücretsiz katmanda aylık kredi limiti var: günlük mumlar günde bir kez çekilip diske önbelleklenmeli.

**`aday.py` durumu:** bu bölümün ilk halinde `aday.py`'nin eksik parçaları (`A.EVREN`, `A.gunluk_simulasyon`) not edilmişti; **v1.5'te tamamlandı** (yukarıdaki "v1.5'te değişenler" bölümüne bakın). Hacim notu geçerli: `aday.py` hacim filtresi Yahoo `Close × Volume` (lot) kullanır; veri katmanı İş Yatırım'a taşınırsa hacim TL → lot dönüşümü gerekir.

**Güvenlik notu:** `telegram_ayar.json` içindeki bot anahtarı bu çalışma sırasında sohbete yüklendi. Kullanıcı anahtarı yenilememeyi seçti (risk düşük ama sıfır değil; bildirimler yanlış karara yol açacak sahte mesajla taklit edilebilir). Dosya GitHub/Drive gibi yerlere konacaksa ya da paylaşılacaksa önce BotFather'dan `/revoke` ile yenilenmeli. Bürküt anahtarı hiçbir yere yüklenmemeli.


## v1.4'te değişenler: ışıklı ve açıklamalı Telegram mesajları (28.11.2026)

**İstek:** `/durum` çıktısında İZLENENLER altındaki hisseler tek satırdı (örn. "THYAO 314,00: 📈 Yükseliş trendi"); ne yapılacağı, ne zaman girilip çıkılacağı yazmıyordu. Sattığınız ve elinizdeki tüm hisseler için sinyal lambası ve açıklama istendi; mesajın uzaması sorun değil.

**Değişiklik (yalnızca `uyari.py`; `analiz.py` v1.3 ile aynı, `app.py`'de yalnızca sürüm etiketi):**
- **Elde olmayan (izlenen) hisse** her komut ve bildirimde şu biçimde yazılır: ışık + kısa başlık; CCI/RSI/%B değerleri; **Şimdi:** ne yapmalı; **Ne zaman girilir:** hangi koşul ve hangi seviyeler (orta bant, EMA12, EMA50, önceki 5 günün dibi, güncel CCI); **Uzak dur / vazgeç:** hangi durumda sinyal bozulur. AL sinyalinde bunun yerine **Plan** (stop, hedef, örnek lot, en çok kayıp TL) ve **Vazgeç** gelir.
- **Işıklar:** 🟢 alınabilir (AL sinyali) · 🟡 bekle, hazırlan (yükseliş trendi ama giriş için erken; dipte dönüş bekle) · 🟠 dikkat, kovalama (üst banda yakın, aşırı alım) · 🔴 uzak dur (trend bozuldu) · ⚪ nötr. Mesajın sonunda bu açıklama yazar.
- **Elde tutulan hisse** her yerde ayrıntılı: karar ve gerekçe, önerilen stop, **Ne zaman çıkılır** (stop seviyesi, fiyatın stopa TL ve % uzaklığı), hedefiniz varsa **Kâr al**, **Dikkat** (EMA50'ye göre trend), **Kâr al sinyali** (CCI +125 altına dönüş). Karar ÇIK veya BEKLE ise gerekçe zaten çıkış koşullarını içerir, ek satır eklenmez.
- **Satılmış hisse:** izleme listesindeki hissede, portföyden en son satışınız gösterilir: tarih, lot, fiyat, K/Z ve **satıştan beri fiyat değişimi** (örn. THYAO). Sattığınız ama `hisseler.txt`'de olmayan hisse varsa `/durum` sonunda `/ekle KOD` hatırlatması çıkar (otomatik izlenmez).
- `/durum`, `/portfoy`, `/KOD` ve zamanlı bildirimler (AL sinyali, karar değişimi) aynı metin üreticilerini kullanır. Bildirim **kuralları** (ne zaman mesaj gelir) değişmedi: yalnızca mesajın içeriği zenginleşti.
- **Mesaj bölme:** liste uzayınca (25 hisse ≈ 3 mesaj) Telegram'ın 4096 karakter sınırı için metin artık hisse bloklarının arasından bölünür; bir hissenin açıklaması iki mesaja yarım kalmaz.

**İlk gerçek çalıştırma (28.11.2026, kullanıcı ekran görüntüleriyle):** `Uyari_Baslat.bat` çalıştı; Telegram'a "Uyarı programı başladı", `/yardim` ve `/durum` cevapları geldi; 14:00 zamanlı kontrol mesajı (TUPRS AL sinyali, örnek lot) geldi; THYAO satışı sonrası THYAO "İZLENENLER" altında göründü. Yani gerçek Telegram ve Yahoo bağlantısı çalışıyor.

**Test:** üç dosya derleniyor. Sahte Yahoo verisi ve sahte Telegram ile: tüm ışık durumları (AL, trend, güçlü trend/üst bant, aşırı alım, dipte, alt banda yakın, SAT, nötr) için metin üretimi; elde olan hisse (hedef/stop'lu ve stop'u kırılmış); satılmış hisse (son satış satırı); `/TUPRS`, `/ASELS`, `/THYAO`; 25 hisselik listede mesaj bölme (3 parça, hepsi 4096 altı, her parça blok başında); bildirim üretimi. Fiyatlar sahte olduğu için kararların içeriği anlamsız, yalnızca biçim ve mantık sınandı. **Yeni metinler gerçek veriyle ilk kez sizin ekranınızda görülecek.** Bakılacaklar: seviyeler (EMA50, orta bant) gerçek grafikle tutuyor mu, açıklamalar anlaşılır mı, mesaj sayısı rahatsız ediyor mu.

## v1.3'te değişenler: Telegram uyarı programı hata düzeltmeleri (28.11.2026)

**Belirti:** `Uyari_Baslat.bat` çalışınca `telegram_ayar.json içindeki "token" boş veya biçimi hatalı (123456789:AAH... gibi olmalı).` yazıp kapanıyordu.

**Neden 1 (asıl sebep):** `telegram_ayar.json` içinde `"token": ""` boştu; program doğru davrandı, anahtar hiç girilmemişti. Program anahtar yoksa yalnızca çıkıyor, ne yapılacağını yeterince söylemiyordu.

**Neden 2 (henüz görünmemiş ikinci hata):** klasördeki `hisseler.txt` ilk tasarımın eski biçimindeydi (`THYAO pozisyonda 333,75 331,25 337,50`, `ASELS izle 280 276 288`). Yeni okuyucu satırı boşluk/virgülle böldüğü için `333`, `75`, `331`, `25`, `337`, `50`, `280`, `276`, `288` ve `IZLE` de hisse kodu sayıldı (13 "hisse", 10'u sahte). Anahtar girilseydi bu sahte kodlar için Yahoo verisi gelmez, yarıdan fazlası hatalı çıkar ve her kontrolde yanlış "⚠️ Veri alınamadı" mesajı gelirdi.

**Düzeltmeler:**
- `uyari.py` → `telegram_hazirla`: anahtar **boşsa** bunu açıkça yazar; biçim hatalıysa karakter sayısını söyler (anahtarın kendisini asla yazmaz). Program konsolda açıksa (bat dosyasıyla) **anahtarı oracıkta yapıştırmanızı ister**, doğruysa `telegram_ayar.json`'a kendisi yazar; dosyayı elle düzenlemek gerekmez. Boşluk, tırnak, `<>` ve baştaki `bot` öneki (API adresinden kopyalayınca gelir) otomatik temizlenir.
- `analiz.py` → `kod_temizle`: hisse kodu **harfle başlamak** zorunda (`333`, `75` artık geçersiz; `A1CAP` gibi rakam içeren gerçek kodlar geçerli). `liste_yukle`: eski biçimdeki `izle` / `pozisyonda` sözcükleri yok sayılır. Eski biçimli dosyanızdan artık yalnızca `THYAO, ASELS, TUPRS` okunur.
- `app.py`: yalnızca `APP_SURUM = "1.3"`.

**Eski biçimdeki giriş/stop/hedef sayıları** (THYAO 333,75 / 331,25 / 337,50 ve ASELS 280 / 276 / 288) v1.2'den beri hiçbir yerde kullanılmaz; okunmaz ve yok sayılır. Stop/hedef istiyorsanız uygulamadaki Portföy sekmesinden girilir (yalnızca portföydeki hisseler için). `hisseler.txt` ilk kez uygulama veya Telegram (`/ekle`, `/cikar`) tarafından kaydedilince temiz biçimde yeniden yazılır.

**Eski dosyalar (v1.2 öncesi ilk deneme, artık kullanılmaz):** `uyari_bot.py` ve `BIST_Uyari.bat` (ntfy tabanlı eski bot). Çalıştırmayın, silebilirsiniz. `uyari_ayar.json` içindeki `telegram_token`, `telegram_chat_id`, `ntfy_konu`, `kontrol_sn`, `portfoyu_izle`, `komisyon_yuzde` alanları eski sürümden kalmadır; v1.2+ bunları okumaz (zararsız). Kullanılanlar: `kasa` (150.000 korunur), `risk_yuzde`, `tek_hisse_yuzde`; `maliyet_yuzde` ile `kontrol_saatleri` ilk uygulama açılışında/varsayılanla gelir. Eski `komisyon_yuzde: 0.1` değeri devralınmaz: komisyon+kayma için uygulamadaki kenar çubuğu ayarına bakın.

**Sizin yapmanız gereken:**
1. `uyari.py`, `analiz.py`, `app.py`, `proje_durum.md` dosyalarını `D:\trading\fibabanka` içindeki eskilerin üstüne kopyalayın.
2. `Uyari_Baslat.bat` çalıştırın: anahtarı sorarsa BotFather'dan aldığınız anahtarı yapıştırın (sağ tık = yapıştır), Enter.
3. Bota Telegram'da `/start` yazdıysanız program "Bu sizsiniz? (e/h)" diye sorar: `e`.
4. Telegram'a "Uyarı programı başladı" ve `/durum` cevabı gelmeli. Anahtarı kimseyle paylaşmayın; sızdıysa BotFather'da `/revoke`.

**Test:** `uyari.py`, `analiz.py`, `app.py` derleniyor. Hata mesajı sizin `telegram_ayar.json`'unuzla yeniden üretildi, düzeltme sonrası şu durumlar sınandı: boş anahtar (açık mesaj), kısa/hatalı anahtar, `bot` önekli, tırnaklı, geçerli anahtar, konsoldan geçerli anahtar girişi (dosyaya yazılır), konsoldan boş giriş (kaydedilmez). Sizin gerçek `hisseler.txt` (eski biçim) → `THYAO, ASELS, TUPRS`. Sizin `portfoy.json` ve `hisseler.txt`'nizle sahte Yahoo verisi ve sahte Telegram üzerinden `degerlendir`, `/durum`, `/liste`, `/ekle` çalıştırıldı (hatasız; fiyatlar sahte olduğu için kararların kendisi anlamsız). **Gerçek Telegram ve gerçek Yahoo yine denenmedi** (bu ortamda ağ yok).

## v1.2'de değişenler: Telegram uyarı programı

**Amaç:** Uygulama kapalıyken de izleme listesi ve portföy kontrol edilsin; "ne zaman girmeli / çıkmalı / beklemeli" bilgisi telefona (Telegram) düz metin olarak gelsin. Grafik yok, yalnızca karar ve seviyeler.

**Yeni dosyalar:** `uyari.py` (Streamlit gerektirmez), `Uyari_Baslat.bat`, `hisseler.txt`, `telegram_ayar.json`, `uyari_ayar.json`, `uyari_durum.json`, `uyari_gecmis.csv` (son beşi çalışırken kendiliğinden oluşur).

- **`hisseler.txt`:** izleme listesi. Her satıra bir hisse kodu; `#` yorum; virgül/boşlukla ayrılmış kodlar da okunur; tekrar ve geçersiz kodlar atılır. Uygulama ilk açılışta yoksa varsayılan 25 hisseyle oluşturur. Uygulamada "Listeye Ekle ve Seç" ile eklenen hisse dosyaya yazılır; Telegram `/ekle`, `/cikar` da aynı dosyayı değiştirir. (v1.4 notu: satılmış hisse listede kaldıkça izlenmeye ve ışıklı öneriyle gösterilmeye devam eder.) Dosyayı elle düzenleyebilirsiniz; uygulama veya Telegram kaydedince açıklama satırları yeniden yazılır. Uygulama listeyi yalnızca oturum başlarken okur: Telegram'dan değişiklik yaptıysanız sayfayı yenileyin.
- **Kontrol (`uyari.py`):** `Uyari_Baslat.bat` ile elle başlatılır (otomatik başlatma YOK, bilinçli karar), kapatınca durur. Hafta içi 11:00, 14:00 ve 18:20'de (`uyari_ayar.json` → `kontrol_saatleri`, Türkiye saati) listedeki ve portföydeki hisseleri **uygulamadaki aynı kurallarla** değerlendirir: elde olmayan hisse için `gunluk_sinyal`, elde olanlar için `pozisyon_karari` (stop kırıldı/BEKLE/kâr al/azalt/ilave/tut). Program geç başlarsa kaçırılan slotlardan yalnızca sonuncusu çalışır. Son mumu bugüne ait olmayan hisse (tatil, Yahoo gecikmesi) atlanır. 18:00 sonrası kontrol "kapanış" sayılır; gün içi kontroller bildirime "kapanışa kadar değişebilir" notu ekler.
- **Bildirim kuralı:** yalnızca durum DEĞİŞİNCE. Elde tutulan hissede karar değişirse (örn. TUT → ÇIK/BEKLE/KÂR AL, BEKLE → TUT) bildirilir; ilk görülen TUT sessiz. Elde olmayan hissede yalnızca AL sinyaline geçince bildirilir (SAT/ÇIK yalnızca elde tutulan hisse içindir, açığa satış önerilmez). Aynı durum tekrar bildirilmez. İzlenenden portföye (alınca) veya portföyden çıkınca karşılaştırma sıfırlanır. İlk çalıştırmada o an eylem gerektiren durumlar bir kez bildirilir. Mesaj gönderilemezse durum kaydedilmez, sonraki turda yeniden denenir. Mesajlar arasında 1,1 sn beklenir (Telegram sınırı).
- **Mesaj içeriği (kararla verildi: her şey açık):** lot, ortalama maliyet, güncel fiyat, değer, K/Z (TL ve %), ağırlık, karar ve gerekçe, stop (önceki 5 günün dibi veya sizin stop'unuz), önerilen stop. AL sinyalinde örnek plan: stop, hedef (Bollinger orta bandı), risk/ağırlık sınırlarına göre lot, stop'ta en çok kayıp TL. Piyasa oynaklığı yüksekse (BIST 100) risk çarpanı uygulanır.
- **Telegram komutları** (yalnızca sizin sohbetinizden gelenler işlenir; başka sohbetler yok sayılır): `/durum` (tüm hisseler), `/portfoy` (pozisyonlar, K/Z, kararlar), `/ASELS` veya `/hisse ASELS` veya düz `ASELS` (tek hisse), `/liste`, `/ekle KOD [KOD...]` (Yahoo'da veri varsa listeye yazar), `/cikar KOD`, `/yardim`. Komutlar 4 dk'lık veri önbelleğini kullanır.
- **Veri hatası uyarısı:** hisselerin yarısından fazlası için veri gelmezse Telegram'a tek mesaj gider; hiç veri gelmezse (bağlantı yok) kontrol en çok 3 kez yeniden denenir.
- **Uyarı geçmişi:** gönderilen her bildirim `uyari_gecmis.csv` (Excel'de açılır, `;` ayraçlı) dosyasına yazılır; kuralların gerçekten işe yarayıp yaramadığına sonradan bakmak için.
- **Kasa/risk ayarları:** `uyari_ayar.json` (kasa, işlem başı risk %, tek hisse %, komisyon %, otomatik risk, kontrol saatleri). Uygulama kenar çubuğundaki dört ayarı bu dosyaya yazar. **Uygulamayı en az bir kez açın**; açılmadıysa varsayılanlar (kasa 100.000 TL, risk %1, tek hisse %25, maliyet %0,05) kullanılır. Kontrol saatlerini dosyadan elle değiştirirsiniz (uygulama onlara dokunmaz).
- **Portföy bağlantısı:** `portfoy.json` okunur (yalnızca okunur). Uygulamadaki elle fiyat girişi oturumluk olduğu için uyarı programı kullanmaz; fiyat Yahoo günlük verisidir. Portföydeki hisselerin dip-dönüşü geçmiş sınaması (BEKLE kararına girer) uygulamadaki gibi çalıştırılır (6 saat önbellek, ilk seferde yavaş olabilir).
- **Kurulum (telefon ve bilgisayar):**
  1. Telegram'da `@BotFather` ile bot oluşturulur; anahtar (token) alınır, bota `/start` yazılır. (Yapıldı: bot `@bist_uyari_123_bot`.)
  2. `app.py`, `analiz.py`, `uyari.py`, `Uyari_Baslat.bat` aynı klasöre (`D:\trading\fibabanka`) konur.
  3. `Uyari_Baslat.bat` çalıştırılınca `telegram_ayar.json` şablonu oluşur. v1.3'ten beri program anahtarı konsolda sorar ve kendisi kaydeder; elle yapıştırmak isterseniz `"token"` alanına yazıp kaydedin.
  4. Tekrar `Uyari_Baslat.bat`: program bota yazan kişiyi bulur ve "Bu sizsiniz? (e/h)" diye sorar; `e` denince sohbet kimliği (chat_id) kaydedilir ve program çalışmaya başlar. Telegram'a "Uyarı programı başladı" mesajı gelir.
  5. Deneme için `python uyari.py --test` (deneme mesajı), `python uyari.py --simdi` (bir kontrol turunu hemen çalıştırır, tatilde de).
- **Güvenlik:** anahtar yalnızca `telegram_ayar.json` içinde durur, hiçbir çıktıya/loga yazılmaz; paylaşmayın. Sızarsa BotFather'da `/revoke`. Telegram mesajları uçtan uca şifreli değildir (lot/TL bilgisi bulutta saklanır); hesapta iki adımlı doğrulama açılması önerildi.
- **Kasıtlı olarak yapılmayanlar:** otomatik başlatma ve günlük "kalp atışı" mesajı (bilgisayar açık bırakılıyor; sorun yaşanırsa eklenecek), alım saati ve günlük portföy özeti (v1.7), gün içi ORB uyarısı (tavan/taban elle girildiği için), otomatik emir gönderme, mobil uygulama (telefondan yalnızca Telegram).
- Değişen dosyalar: `analiz.py` (`VARSAYILAN_LISTE`, `kod_temizle`, `liste_yukle`, `liste_kaydet`, `ayar_yukle`, `ayar_guncelle`), `app.py` (liste dosyadan okunur/yazılır, ayar eşitleme, `APP_SURUM` 1.2, `VARSAYILAN_LISTE` artık `analiz.py`'den), yeni `uyari.py` ve `Uyari_Baslat.bat`. `BIST_Analiz.bat` değişmedi.
- **Test:** `uyari.py` sahte Yahoo verisi ve sahte Telegram ile **47 senaryo + 6 kurulum senaryosuyla** uçtan uca sınandı, hepsi geçti: liste/ayar dosyaları, AL/ÇIK/TUT üreten sentetik hisseler, bildirim kuralları (tekrar yok, AL→YOK→AL, portföye geçiş sessiz), tüm komutlar, uzun mesaj bölme, anahtar gizleme, hafta sonu/ilk saat/kaçırılan slot/yeni gün zamanlaması, bayat veri atlama, veri yokken 3 deneme, yetkisiz sohbetin yok sayılması, ilk çalıştırmada eski mesajların atılması, chat_id bulma ve onayı. `app.py`, `analiz.py`, `uyari.py` derleniyor. **Gerçek Yahoo, gerçek Telegram ve İş Yatırım bağlantısı denenmedi** (bu ortamda ağ ve yfinance/streamlit yok); **Streamlit arayüzü (liste ekleme, ayar eşitleme) denenmedi.** İlk çalıştırmada Telegram'a gelen mesajlara, `/durum` cevabına ve uygulamada `hisseler.txt` oluşmasına bakın; hata çıkarsa konsol mesajını paylaşın.

## v1.1'de değişenler: Momentum grafiği

- **Momentum (10) bölmesi:** TradingView'daki "Momentum" (MOM) göstergesi: kapanış − 10 bar önceki kapanış, kaynak kapanış, mavi çizgi ve kesikli sıfır çizgisi. Göstergeli grafiklerin (Grafik sekmesi ve Canlı Plan'da "Göstergeleri de göster" açıkken) en altına, RSI'ın altına **dördüncü bölme** olarak eklendi. Zaman ekseni ve dikey işaretleyici dört bölmede birlikte hareket eder; zaman ekseni artık en alttaki Momentum bölmesinde görünür.
- **Etiket ve özet:** Momentum bölmesinin üstündeki etiket imleç altındaki mumun değerini yazar (0 üstü yeşil, altı kırmızı); grafik altındaki "Son değerler" satırına Momentum(10) eklendi.
- **Birim:** Momentum fiyat farkıdır (TL), yüzde değildir; bu yüzden hisseler arası kıyaslanamaz. Yüzde/göreli momentum (hisse − BIST 100) yok, yapılacaklarda.
- **Yalnızca görsel:** Momentum hiçbir karar kuralına (plan koşulları, Portföy uyarıları, Tarayıcı, Telegram uyarıları) girmedi; geçmişte sınanmadı.
- Grafik yüksekliği 780 → 935 px oldu (dördüncü bölme için).
- **Test:** `app.py` derleniyor ve şablondaki JavaScript sözdizimi `node --check` ile doğrulandı. Grafiğin tarayıcıda görünümü, bölme yükseklikleri ve senkron hareket **denenmedi**.

## v1.0'da değişenler

- **Giriş çizgisi:** grafiklerde "Giriş" seviyesi artık "Canlı" çizgisi gibi **ince (kalınlık 1) ve düz**, rengi **yeşil** (#16a34a; önceden kalın mavi). Canlı Plan grafiğinde (`HTML_PLAN`) ve Grafik sekmesi / göstergeli plan grafiğinde (`tv_grafik_ciz` seviyeleri) uygulandı; Canlı Plan grafiğindeki üst etiket yazısında "Giriş" de yeşil oldu.
- Hedef çizgisi de yeşil ama kesikli ve etiketi "Hedef"; Giriş düz ince yeşil. Ödül bölgesi zemini yeşil olduğundan çizgi o bölgenin alt sınırında görünür. Karışıklık olursa Giriş için farklı bir ton seçilebilir.
- **Sürüm numarası:** `app.py` başında `APP_SURUM`; başlığın altında "Sürüm vX.Y" gösterilir.
- **Test:** `app.py` hatasız derleniyor; yalnızca renk/kalınlık değeri değişti.

## Önceki sürüm (numarasız, 22.11.2026): kapanan pozisyonlar ve toplam K/Z

- **Grafiklere hacim:** Grafik sekmesinde ve Canlı Plan grafiğinde fiyat bölmesinin altına hacim çubukları eklendi (yeşil = kapanış ≥ açılış, kırmızı = düşüş). Üstteki etiket imleç altındaki mumun hacmini yazar; Grafik sekmesinde ayrıca son 20 mumun ortalamasına göre oran (ort. ×N). Hacim yeni bölme değil, fiyat bölmesinin alt %20'sinde; fiyat ekseni bu yüzden biraz küçüldü. Tarayıcıda görünümü denenmedi.
- **İzleme listesi hisse ekleme:** kenar çubuktaki "Listede Olmayan Hisse Ekle" alanı artık portföydeki gibi aranabilir açılır menü (`BIST_KODLARI`, listede olmayan kod yazılıp Enter ile eklenebilir; listede zaten olanlar menüde çıkmaz). Arayüzde denenmedi.
- Fintables ekran görüntülerine göre: hisse kapandıktan (lot 0) sonra da kartında **toplam K/Z (TL ve %)**, toplam alış tutarı ve **dönem (ilk işlem → son işlem)** görünür; "Geçmiş işlemler" başlığında dönem ve toplam K/Z yazar (🟢/🔴).
- Hisseler **Açık pozisyonlar** ve **Kapanan pozisyonlar** başlıkları altında ayrı listelenir. Özet tablosuna "Dönem" ve "Toplam K/Z (%)" sütunları eklendi. Toplam K/Z % = toplam K/Z ÷ toplam alış tutarı (komisyonlu).
- Kart kodu `hisse_karti` fonksiyonuna alındı. `analiz.py` değişmedi.
- **Test:** `app.py` derleniyor; arayüzde denenmedi. Kapanan hissede güncel fiyat gösterilmiyor (Fintables'ta var), fiyat çekimi yavaşlatmamak için eklenmedi.

## Önceki sürüm: portföyde hisse bazlı kartlar (Fintables tarzı)

- **Hisse bazında özet tablosu:** portföyde işlemi olan her hisse listelenir; **lotu sıfıra inmiş (kapalı) hisse de kalır**, siz "hisseyi sil" diyene kadar. Sütunlar: durum (açık/kapalı), lot, toplam alış, toplam satış, gerçekleşen K/Z, gerçekleşmemiş K/Z, toplam K/Z.
- **📂 Hisselerim kartları (her hisse için açılır kart):** eldeki lot, ort. maliyet, gerçekleşen ve gerçekleşmemiş K/Z; **➕ Ekle (AL)** ve **➖ Çıkış (SAT)** formları (lot, fiyat, tarih, komisyon; satışta "tüm lotu sat" kutusu); hissenin işlem listesi (her satışın **tutarı ve K/Z'si, TL ve %**); onay kutulu **🗑️ hisseyi portföyden sil** (hissenin tüm işlemlerini ve stop/hedefini siler). Örnek: 5 lotun 2'sini satınca o satışın tutarı ve kâr/zararı satırda görünür, 3 lot açık kalır.
- Satış K/Z, satış anındaki ağırlıklı ortalama maliyete göre ve komisyon düşülerek hesaplanır (hesap mantığı değişmedi).
- `analiz.py`: `portfoy_hesapla` kapanan satırlarına `İşlem ID` ve `Tutar (TL)` (komisyon sonrası net) eklendi. `app.py`: eski "Kapanmış işlemler" bölümünün yerine yukarıdaki özet ve kartlar geldi; `islem_ekle` yardımcısı.
- **Test:** iki dosya derleniyor; ASELS 5 lot alış + 2 lot satış örneği `portfoy_hesapla` ile hesaplandı (K/Z 11,29 TL, tutar 719,64 TL). Arayüz (formlar, kartlar) Streamlit kurulu olmadığından **denenmedi**; ilk çalıştırmada kartları deneyin. Fintables'ın ekranı görülmeden, bilinen genel düzene göre yapıldı; farklı istediğiniz alan/görünüm varsa ekran görüntüsü paylaşın.

## Önceki sürüm: portföyde işlem düzeltme ve hisse kodu arama

- **✏️ İşlemi düzelt (Portföy → "İşlem geçmişi, silme ve dışa aktarma"):** kayıtlı bir işlem seçilir; hisse kodu, yön, lot, fiyat, tarih ve komisyon mevcut değerlerle dolu gelir, değiştirilip kaydedilir (örn. ASELS 6 lot yerine 5). Kayıttan önce tüm geçmiş yeniden hesaplanır; eldekinden fazla satış gibi tutarsızlık doğuracak düzeltme reddedilir ve sebep yazılır. Düzeltme sonrası pozisyonu kapanan hisselerin stop/hedefi temizlenir. Stop/hedef düzeltmesi mevcut ayrı formdan yapılır.
- **Hisse kodu arama:** "İşlem ekle" formundaki kod alanı artık açılır arama kutusu (`st.selectbox(accept_new_options=True)`): "T" yazınca T içeren kodlar listelenir. Liste = `BIST_KODLARI` (~130 kod) + izleme listesi + portföydeki kodlar; listede olmayan kod tam yazılıp Enter ile eklenebilir. Streamlit araması baştan eşleşmeyi öne almaz, kodun her yerinde eşleşebilir. Yeni Streamlit sürümü gerekir (hata verirse `pip install -U streamlit`).
- `app.py` değişti (`BIST_KODLARI`, kod alanı, düzeltme formu); `analiz.py` değişmedi.
- **Test:** `app.py` hatasız derleniyor. Streamlit bu ortamda kurulu olmadığından arayüzde (AppTest dahil) **denenmedi**. İlk çalıştırmada düzeltme formunu ve kod aramasını deneyin.

## Önceki sürüm: veri kaynağı (İş Yatırım) ve "tüm geçmiş" analizi

- **Araştırma verisi artık "alınabilen en eski günlük veri":** 10 yıl sabiti kalktı. Önce **İş Yatırım "Tarihsel Fiyat Bilgileri"** sayfasının arka plandaki veri adresinden (`analiz.isy_gunluk`), olmazsa **Yahoo `period="max"`** ile çekilir. Elde kaç yıl varsa analiz ona göre çalışır (en az ~3 yıl gerekir); ekranda "Veri kaynağı: … N gün, başlangıç → bitiş (X yıl)" yazar. İş Yatırım alınamazsa sebep sarı uyarıyla gösterilir ve Yahoo kullanılır.
- **İş Yatırım yanıtı BIST 100 değerini de içerir:** mevsimsellikteki "endekse göre fazla getiri" için ayrı XU100 indirmesine gerek kalmaz (yoksa Yahoo XU100 kullanılır).
- **Önemli kısıtlar (İş Yatırım verisi):** sayfa **açılış fiyatı vermez** → açılış = önceki kapanış kabul edilir (analizde "ertesi gün açılıştan al" yerine "sinyal günü kapanışından al" olur, hafifçe iyimser). Fiyatın bölünme/bedelsiz için **düzeltilmiş olup olmadığı doğrulanmadı**; düzeltilmemişse sıçrama uyarısı ve ±60 gün dışlama devreye girer. Sayfada "Düzeltilmiş / Düzeltilmemiş Fiyat" seçimi var; veri adresindeki karşılığı bilinmediği için kullanılmıyor.
- **Veri adresi resmi API değildir.** Sayfanın kendi çağrısıdır; İş Yatırım değiştirirse çalışmayabilir (uygulama Yahoo'ya döner). Adres ve alan adları (`HGDG_TARIH`, `HGDG_KAPANIS`, `HGDG_MIN`, `HGDG_MAX`, `HGDG_HACIM`, `END_ENDEKS`) bu ortamdan **doğrulanamadı**, yalnızca bilinen biçime göre yazıldı. Araştırma sekmesindeki **"🔌 İş Yatırım veri kaynağını dene"** düğmesi bağlantıyı ve ilk/son satırları gösterir; hata çıkarsa mesajı paylaşın.
- Kişisel kullanım amaçlıdır. İş Yatırım uyarı notu verilerin yeniden yayımlanamayacağını belirtir (Matriks/BIST kaynaklı; veriler en az 15 dk gecikmeli).
- **Çok eski dönem uyarısı:** 2000'li yılların yüksek enflasyon/kriz rejimi sonuçları bugünden farklı olabilir; endekse göre fazla getiri bunu kısmen azaltır ama ortadan kaldırmaz. Çok uzun geçmişte kural "uyuyor" çıksa bile son yıllarda (sınama dilimi) de tuttuğuna bakın.

## Önceki sürüm: 🔬 Araştırma sekmesi ve "dipte stop" düzeltmesi

**Çıkış noktası (ASELS):** Portföy sekmesi, stop (önceki 5 günün dibi) kırılınca Bollinger alt banda iğne atmış, RSI ve CCI aşırı satımda olan hisse için bile hemen "TAMAMEN ÇIK" diyordu. Gösterge bağlamı hiç hesaba katılmıyordu.

- **Yeni karar: 🟠 BEKLE ("stop kırıldı ama dipte: dönüş teyidi bekle").** Şu üç koşul birlikte varsa çıkış yerine bekleme önerilir: son 2 günde alt banda iğne ve bant içinde kapanış, son 3 günde RSI ≤ 35, son 3 günde CCI ≤ −100. Teyit: bir sonraki günlük kapanışın stop üstünde olması.
- **Bekleme sınırları (yine ÇIK denir):** (1) fiyat iğne dibinin %3 altına inerse (felaket stopu); (2) üst üste 2 kapanış stop altında kalırsa (dönüş gelmedi); (3) o hissede üçlü dip dönüşü kuralı uzun geçmiş sınamasında hissenin kendi ortalamasından iyi çıkmadıysa (bekleme gerekçesi yok).
- **Sizin girdiğiniz stop'a dokunulmaz:** yalnızca varsayılan teknik stop (önceki 5 günün dibi) için bekleme tanınır. Stop'u siz girdiyseniz kırılınca doğrudan ÇIK denir.
- Uyarı metnindeki tekrar (aynı stop cümlesinin iki kez yazılması) giderildi.

**🔬 Araştırma sekmesi (yeni):**
- **Gösterge uyumu (alınabilen tüm günlük geçmiş):** seçili hisse için beş kural ayrı ayrı sınanır: Bollinger alt bant iğne dönüşü, RSI 30 üstüne dönüş, CCI −100 üstüne dönüş, CCI −125 üstüne dönüş ve üçü birden. Her olay için ertesi gün açılıştan alıp 5/10/20 gün sonra kapanışta çıkış varsayılır (maliyet düşülür). Tabloda: işlem sayısı, ortalama getiri, isabet oranı, hissenin her gün alınsaymış ortalamasına göre **fazla getiri** (hissenin kendi yükselişi sayılmaz), ortalama en kötü düşüş, t değeri, eğitim/sınama ayrımı ve sonuç (✅ uyuyor / ❌ uymuyor / ❔ belirsiz). "Uyuyor" için ≥12 işlem, t ≥ 2 ve sınama döneminde de pozitif fazla gerekir.
- **Mevsimsellik:** ay bazında ortalama/medyan getiri (veri kaynağı yukarıdaki gibi), yükselen yıl oranı, **BIST 100'e göre fazla getiri** ve endeksi geçen yıl oranı (enflasyon ve endeks yükselişi sonucu çarpıtmasın diye karar fazla getiriye göre verilir), yıllara göre dağılım grafiği. "Güçlü" etiketi: ≥8 yıl, yılların ≥%70'inde aynı yön, |t| ≥ 2, ilk ve son yarıda aynı işaret. İçinde bulunulan ay (kısmi) istatistiğe katılmaz.
- **Liste taraması:** izleme listesindeki tüm hisseler için tek tabloda: üçlü dip dönüşü durumu, en tutarlı gösterge, bu ayın mevsimi, güçlü yükseliş ayları. Altında **çoklu test uyarısı**: kaç hisse-ay hücresi sınandı, kaçı "güçlü" çıktı, şansla kabaca kaçı beklenir (~%3 varsayımı). Çıkan sayı şansla beklenenin belirgin üstünde değilse mevsimsellik kanıtı zayıftır.
- **Veri hatası koruması:** günlük %20 üstü sıçrama (bölünme/bedelsiz düzeltme hatası şüphesi) bulunursa çevresindeki ±60 gün sınamadan çıkarılır ve uyarı yazılır.
- **Portföye bağlantı:** Portföy sekmesi her açık pozisyon için bu araştırmayı çalıştırır (6 saat önbellek); üçlü dip dönüşü sonucu yukarıdaki BEKLE/ÇIK kararına girer. Bu ayın mevsimi "güçlü" veya "eğilim var" ise uyarıya bilgi olarak bir satır eklenir; **karar mevsime göre değişmez.**
- **TradingView:** geçmiş vermediği (yalnızca o anki al/sat özeti) için sınanamaz, eklenmedi. Kullanıcı şartları da belirsiz.
- `analiz.py`: `dip_serisi`, `dip_donus_var`, `gosterge_arastir`, `mevsimsellik` eklendi; `pozisyon_karari`ya `gosterge` parametresi ve BEKLE kararı eklendi. `app.py`: `veri_uzun`, `arastirma_al`, `mevsim_notu`, yeni sekme.

## Önceki sürüm: 💼 Portföy sekmesi

- **İşlem kaydı:** hisse, AL/SAT, lot, fiyat, tarih, komisyon+kayma %, isteğe bağlı stop ve hedef. Kayıtlar `app.py` ile aynı klasördeki `portfoy.json` dosyasında saklanır (kalıcı; her kayıtta atomik yazım + `portfoy.json.bak` yedeği). Dosya bozuksa uygulama üzerine yazmaz, hata verir.
- **Hesap:** ağırlıklı ortalama maliyet (alış komisyonu maliyete dahil), gerçekleşmemiş K/Z (olası çıkış maliyeti düşülerek), gerçekleşen K/Z (kısmi satışlar dahil), toplam K/Z, kasaya göre ağırlık. Açığa satış yok: eldekinden fazla satış reddedilir. İşlemler tarih sırasına göre işlenir.
- **Güncel fiyat:** Yahoo günlük verisinin son fiyatı (~15 dk gecikmeli); isteğe bağlı elle fiyat girişi (aracı kurum ekranından).
- **Pozisyon uyarıları (kural tabanlı), öncelik sırasıyla:** stop kırıldı → TAMAMEN ÇIK (dipte iğne+RSI+CCI varsa BEKLE; ayrıntı yukarıda); hedef geldi → KÂR AL (yarısını sat, stop'u maliyete çek); günlük SAT sinyali → kârdaysa KÂR AL, zarardaysa ÇIK; ağırlık limiti aşıldı → AZALT (kaç lot); üst bant → kısmen kâr al / ilave yapma; günlük AL sinyali + trend yukarı + zarar %3'ten az → İLAVE (lot, risk ve ağırlık limitine göre sınırlı); dipte → TUT/dönüş bekle; aksi halde TUT + önerilen stop. **Zarardaki veya trend aleyhindeki pozisyona ekleme önerilmez** (ortalama düşürme riski).
- **Stop:** sizin girdiğiniz stop; yoksa önceki 5 günün dibi (bugünkü mum hariç). %5 üstü kârda stop'u maliyete çekme önerisi.
- Stop/hedef güncelleme formu, işlem geçmişi, tutarsızlık yaratan silmeyi reddeden silme, CSV indirme.
- `analiz.py`: `portfoy_hesapla`, `pozisyon_karari`, `portfoy_yukle`, `portfoy_kaydet` eklendi. `app.py`: yeni sekme, `PORTFOY_YOLU`.

## Önceki sürümde: hızlı giriş paneli

- **Hızlı giriş paneli (Canlı Plan sekmesi):** Aracı kurum ekranındaki (Fiba Yatırım) tavan, taban ve canlı fiyat tek bir formda girilir; panel hangi aracı kurumdan olursa olsun çalışır. Enter veya "Uygula" ile hepsi birlikte işlenir (her tuşta yeniden hesaplama yok).
  - Virgüllü/noktalı giriş kabul edilir: `312,50`, `312.5`, `1.234,50`, `₺312,5 TL`.
  - "➖ 1 adım / ➕ 1 adım": fiyatı Borsa İstanbul fiyat adımı (tick) kadar kaydırır; 20 TL, 50 TL gibi bant geçişlerinde doğru adımı kullanır.
  - "↺ Yahoo değerleri": üç alanı Yahoo verisine geri döndürür.
  - Saat: "otomatik (şu anki saat)" varsayılan; kapatılırsa elle seçilir.
  - Yeni işlem gününde alanlar kendiliğinden Yahoo değerine döner (anahtar veri tarihini içerir). Hisse başına ayrı saklanır.
  - Giriş kontrolü uyarıları: tavan ≤ taban; OR aralığı %6'dan geniş; değer fiyat adımına uymuyor; değer Yahoo'daki son fiyattan %10'dan uzak (günlük fiyat sınırı).
  - Okunamayan alan için kırmızı uyarı ve Yahoo değeri kullanılır.
  - Plan, hangi değerlerle hesaplandığını ve Yahoo ile farkı gösteren bir satır yazar.
- `analiz.py`: `sayi_oku`, `bir_adim`, `girdi_kontrol` eklendi (Streamlit'e bağlı değil).
- `app.py`: eski dört `number_input` kaldırıldı, yerine form geldi; tick adımı artık girilen OR tavanından alınıyor.

## Dosyalar

| Dosya | Görev |
| --- | --- |
| `app.py` | Streamlit arayüzü: Canlı Plan (hızlı giriş dahil), Portföy, Geçmiş Test, Grafik (fiyat + CCI + RSI + Momentum bölmeleri), Tarayıcı, Araştırma. Sürüm numarası: `APP_SURUM`. İzleme listesini `hisseler.txt`'den okur/yazar, kasa/risk ayarlarını `uyari_ayar.json`'a eşitler |
| `analiz.py` | Hesaplamalar: tick, giriş ayrıştırma/kontrol, portföy hesabı ve pozisyon kararı, dip dönüşü, gösterge uyumu sınaması, mevsimsellik, VWAP, RVOL, ORB backtest, günlük sinyal, 5 dk simülasyon, **günlük simülasyon (`gunluk_simulasyon`, v1.5)**, piyasa nabzı, veri kalitesi, temel özet, izleme listesi ve uyarı ayarı yardımcıları, **BIST 100 listesi (`EVREN`, v1.5)** |
| `uyari_bot.py`, `BIST_Uyari.bat` | **Eski (ntfy) deneme, kullanılmıyor; silinebilir** |
| `uyari.py` | Telegram uyarı programı: zamanlı kontrol, durum değişimi bildirimi, Telegram komutları, **`/aday` BIST 100 taraması** (`python uyari.py --aday`: yalnızca ekrana yazar; `--aday-gonder`: Telegram'a yollar) ve **her hafta içi kapanıştan sonra otomatik günlük aday taraması (v1.7)**, **gün içi EMA50/ORB uyarıları (v1.12: `orb_veri`, `orb_plan(df5, dg, ayar, carpan, elde_deger) -> dict|None`, `gun_ici_uyarilar(tg, ayar, durum) -> None`)** (Streamlit gerektirmez) |
| `BIST_Analiz.bat` | `streamlit run app.py` (klasör: `D:\trading\fibabanka`) |
| `Uyari_Baslat.bat` | `python uyari.py` (aynı klasör; hata görünsün diye `pause` içerir). `python` komutu bulunamazsa `py uyari.py` yazın |
| `hisseler.txt` | İzleme listesi (her satıra bir kod; eski `KOD izle 280 276 288` biçimindeki satırlardan yalnızca KOD okunur). Uygulama ve Telegram aynı dosyayı kullanır |
| `telegram_ayar.json` | `token` (BotFather anahtarı) ve `chat_id`. **Gizli: paylaşmayın.** |
| `uyari_ayar.json` | Kasa, risk %, tek hisse %, komisyon %, otomatik risk, kontrol saatleri, **`aday_saati`** (v1.7, varsayılan 18:30) ve **`ozet_saati`** (v1.8, varsayılan 18:45); `"kapali"` = o otomatik iş yok. İlk dördü uygulamadan eşitlenir |
| `uyari_durum.json` | Programın hafızası: son bildirilen durumlar, yapılan kontrol slotları, son Telegram mesaj kimliği. Silinirse program ilk çalıştırma gibi davranır (eylem gerektiren durumlar yeniden bildirilir) |
| `uyari_gecmis.csv` | Gönderilen uyarıların kaydı (Excel'de açılır) |
| `portfoy.json` | Portföy işlemleri ve stop/hedefler (ilk kayıtta kendiliğinden oluşur; `.bak` yedeği tutulur). Silmeyin, kopyalayıp saklayın. |
| `kaynak_karsilastir.py` | Yahoo ve İş Yatırım günlük verisini karşılaştırır (28.11.2026). Ayar dosyasına dokunmaz; `karsilastirma.csv` üretir |
| `aday.py` | Aday taraması (v1.5): BIST 100'ü günlük kurallarla tarar, geçmiş sınaması ve simülasyonla süzer, en iyi ≤5 adayı sıralar. Streamlit gerektirmez; `uyari.py` kullanır |
| `gosterge_ayar.json` | **v1.14-v1.16:** gösterge ayarı (aç/kapa, uzunluk, eşik, renk; trend çizgisi aracı açık/kapalı, yeni çizginin rengi/kalınlığı/uzatması). **Çizilen trend çizgilerinin kendisi bu dosyada değil, tarayıcıda saklanır.** Uygulamadaki "📈 Gösterge Ayarları" yazar; bot ve kurallar okur. Yoksa varsayılanlar (v1.13 değerleri + SMA 14/50). Elle düzenlenebilir (geçersiz değer varsayılana döner ve uyarı gösterilir); silinirse varsayılana dönülür |
| `evren.txt` | **İsteğe bağlı.** Varsa aday taramasının evreni bu dosyadır (her satıra bir kod; `#` yorum). Yoksa `analiz.EVREN` (BIST 100, 01.10.2026-31.12.2026) kullanılır. Çeyrek değişikliğinde güncellemek için |

Dosyalar aynı klasörde olmalı. Gerekli paketler: streamlit, yfinance, pandas, numpy (uyarı programı yalnızca yfinance, pandas, numpy ister; Telegram için ek paket gerekmez). Streamlit'in `border=` parametreli `st.form` için güncel sürümü gerekir (eski sürümde hata verirse `border=True` kaldırılır). Grafik kütüphanesi (lightweight-charts 4.2.0) internetten (jsDelivr) yüklenir.

## Karar çerçevesi dokümanına göre uygulama durumu (bist_100_al_m_sat_m_ve_analiz_er_evesi.md)

| Doküman ilkesi | Uygulamada |
| --- | --- |
| Hacim teyidi (ortalamanın belirgin üstü) | Sidebar: min RVOL (varsayılan 1.2). Kritik koşul + geçmiş testte filtre |
| Kapanış kalitesi / uzun üst fitil = sahte kırılım | Üst fitil ≤ 0.5 koşulu (destek) + geçmiş testte filtre |
| Kırılımı kovalama, retest bekle | Kovalama ≤ 0.5R kritik koşul; retest girişi geçmiş testte kırılım girişiyle karşılaştırılır |
| Stopa volatilite payı (ATR) | Stop seçeneği: OR tabanı − 0,5×ATR |
| R:R ≥ 1.5-2 | Koşul listesinde (destek) |
| Kademeli giriş / kâr al / iz süren stop | Plan metninde kademe; +1R'de stop girişe çek seçeneği geçmiş testte ölçülür (kısmi satış ölçülmez) |
| Tek hisse ağırlığı | Sidebar: tek hisse en çok kasanın %25'i (varsayılan) |
| Piyasa oynaklığına göre pozisyon büyüklüğü | BIST 100 (XU100) günlük veriden risk çarpanı (×1 / ×0.75 / ×0.5), otomatik uygulanır (Telegram uyarılarında da) |
| Günlük zarar disiplini | Günlük zarar limiti ve "en fazla N stop" uyarısı |
| Temel analiz (nakit akışı, net borç/FAVÖK, çarpanlar) | Plan sekmesinde bilgi amaçlı Yahoo özeti + bayraklar; sinyali etkilemez |
| TMS 29 uyarısı | Temel kontrol notunda; FAVÖK ≤ 0 bayrağında KAP teyidi önerilir |

## Dokümanın doğrulanan ve doğrulanamayan kısımları

- Doğrulandı: Kasım 2026 endeks bandı (kapanışlar 11.023-11.842; 17 Kasım gün içi en yüksek 11.906; 20 Kasım %2,36 düşüşle 11.131). TMS 29, listeli şirketlerde 2026'da hâlâ uygulanıyor ve oranları bozabiliyor.
- Doğrulanamadı: teknik kuralların (R:R 1.5-2, hacim, retest, ATR payı) BIST'te kâr ettirdiğine dair sayısal kanıt dokümanda yok; bunlar standart kural-ı pratiklerdir. Uygulama bunları kendi geçmiş testiyle sınar.

## Güvenilirlik iyileştirmeleri

- Veri kalitesi kontrolü: bayat veri, eksik mum, sıfır hacim, olağandışı sıçrama uyarıları.
- Elle girilen değerler için yazım hatası kontrolü (yukarıda).
- Parametre taraması eğitim (%70) / sınama (%30) olarak ayrıldı; sıralama yalnızca eğitime göre, sınama sonucu hata payıyla gösterilir. Eğitimde iyi görünüp sınamada tutmayan ayarlar "geçmişe uydurma" olarak işaretlenir.
- Simülasyon eğilimsiz (drift çıkarılmış), 10.000 yol; "al" demez, mesafenin görülme olasılığını verir.
- Günlük kural (CCI ±125 dönüşü) tüm listede havuzlu sınanır.
- Telegram uyarıları: yalnızca sahibin sohbetinden gelen komut işlenir; anahtar hiçbir çıktıya yazılmaz; gönderilemeyen bildirim kaybolmaz (durum kaydedilmez, yeniden denenir).

## Önceki sürümlerde düzeltilen hatalar

Haber adresi ve kelime eşleşmesi, simülasyon eğilimi, OR tavan/taban hesabı, yedek stop, sabit etiket, 4 saatlik mum hizası, tick ve maliyet, AL/SAT liste hatası, grafik ayarlarının uygulanmaması.

## Test durumu

- **v1.16:** ayrıntı yukarıda ("v1.16'da değişenler" → Test). Özet: trend etkileşimi 67 kontrol, grafik senaryoları 401 kontrol, v1.13 ile birebir aynı çıktı; **gerçek tarayıcıda seçme/silme ve kalıcılık denenmedi**.

- **v1.15:** ayrıntı yukarıda ("v1.15'te değişenler" → Test). Özet: etkileşim 44 kontrol, önceki grafik senaryoları 401 kontrol, v1.13 ile birebir aynı çıktı; **gerçek tarayıcıda kalıcılık denenmedi**.

- **v1.14:** ayrıntı yukarıda ("v1.14'te değişenler" → Test). Özet: varsayılan ayarda v1.13 ile birebir aynı çıktı; ayarlı çalışma, ayar katmanı, grafik JS (361 kontrol) ve panel (sahte Streamlit) geçti; **gerçek Streamlit ekranı ve gerçek grafik kütüphanesi denenmedi**.

- **v1.13:** dört dosya derleniyor; `MIN_KR` filtresi çalıştırılarak denenmedi.

- **v1.9:** tablo biçimlendirmesi (renk, ok, biçim) pandas ile sınandı; `app.py` derleniyor. **Streamlit arayüzünde denenmedi.**

- **v1.8:** gerçek `analiz.py` ve sentetik veriyle özet, iz süren stop, saat alanı ve zamanlama senaryoları sınandı, hepsi geçti (ayrıntı v1.8 bölümünde). `app.py` yalnızca derleniyor: **Saat alanları arayüzde denenmedi.**

- **v1.7:** otomatik aday taraması zamanlaması sahte veriyle 12 senaryoda sınandı, hepsi geçti (ayrıntı v1.7 bölümünde). `uyari.py`, `aday.py`, `app.py` derleniyor. **Gerçek Yahoo/Telegram/`analiz.py` ile denenmedi.**

- **v1.5:** dört dosya derleniyor; `gunluk_simulasyon` ve `/aday` akışı sahte veriyle sınandı (ayrıntı v1.5 bölümünde). **Gerçek Yahoo verisiyle ve gerçek Telegram'da `/aday` denenmedi.** BIST 100 listesi tek bir veri sitesinden alındı, resmî dosyayla satır satır karşılaştırılmadı.

- **v1.4:** yeni mesaj metinleri sahte veriyle sınandı; gerçek veride görünümü kullanıcı teyit edecek (ayrıntı v1.4 bölümünde). Gerçek Telegram/Yahoo bağlantısı 28.11.2026'da çalıştı.
- **v1.3:** token/`hisseler.txt` düzeltmeleri sınandı (ayrıntı v1.3 bölümünde); gerçek Telegram/Yahoo denenmedi.
- **v1.2:** `uyari.py` sahte Yahoo ve sahte Telegram ile 47 + 6 senaryoda sınandı, hepsi geçti (ayrıntı v1.2 bölümünde). **Gerçek Yahoo/Telegram ve Streamlit arayüzü denenmedi.** İlk gerçek çalıştırmada gözlenecekler: Telegram'a "başladı" mesajı, `/durum` cevabı (özellikle 25 hissenin Yahoo'dan çekilme süresi), ilk turdaki bildirim yoğunluğu, `hisseler.txt` ve `uyari_ayar.json`'ın oluşması.
- **v1.1:** `app.py` derleniyor; grafik şablonundaki JavaScript sözdizimi `node --check` ile doğrulandı. Momentum bölmesinin tarayıcıda görünümü, yükseklikleri ve bölmeler arası senkron hareketi denenmedi.
- **v1.0:** `app.py` hatasız derleniyor; yalnızca grafik çizgi rengi/kalınlığı ve sürüm etiketi değişti, tarayıcıda görünümü denenmedi.
- **Araştırma sürümünde:** yeni fonksiyonlar sentetik veriyle test edildi: `gosterge_arastir` (beş kural, eğitim/sınama, 3 yıldan kısa veride reddi, bölünme sıçraması işaretleme), `mevsimsellik` (yapay Kasım etkisi bulundu, kısmi ay dışlandı), `dip_donus_var` ve `pozisyon_karari` (BEKLE, ÇIK: geçmişte tutmamış, ÇIK: felaket stopu, ÇIK: 2. kapanış, sizin stop'unuzda doğrudan ÇIK, dipsiz durumda eski davranış). Ayrıca `app.py`, **gerçek Streamlit 1.67.0'ın test aracıyla (AppTest)** sahte Yahoo verisiyle baştan sona çalıştırıldı: hatasız açılış, altı sekme, elle fiyat formu ile ASELS benzeri stop kırılması (ÇIK ve BEKLE yolları), Araştırma sekmesi ve liste taraması geçti.
- **İş Yatırım veri çekici** sahte yanıtlarla test edildi (`value`/`d`/liste yanıt biçimleri, ISO ve `/Date(...)/` tarihleri, boş/eksik sütun/az veri/bağlantı hatası, sıfır gün içi değerlerin düzeltilmesi, Open=önceki kapanış) ve uygulamada hem başarılı hem Yahoo'ya düşme yolu çalıştırıldı. **Gerçek İş Yatırım ve Yahoo `max` yanıtıyla denenmedi:** adres/alan adları ve verinin sağlıklı gelip gelmediği (özellikle eski bölünme/bedelsiz düzeltmeleri) bilinmiyor. Gerçek gösterge/mevsimsellik sonuçlarını bu ortamdan hesaplayıp size rakam veremedim; sonuçları uygulamada siz göreceksiniz.
- **Gerçek tarayıcıda tıklama/görünüm denenmedi** (AppTest yerleşimi ve gerçek tarayıcı davranışını sınamaz).
- **Sentetik rastgele veride bile** bir ay "güçlü yükseliş mevsimi" çıkabildi (12 ay bakmanın bedeli): gerçek sonuçları çoklu test uyarısıyla birlikte okuyun.
- Hızlı giriş sürümünde: `sayi_oku`, `bir_adim`, `girdi_kontrol` fonksiyonları test edildi (virgül/nokta/₺ biçimleri, tick bant geçişleri 19,99↔20,00 ve 49,98↔50,00, uyarı koşulları): geçti. Her iki dosya hatasız derleniyor.
- Portföy: hesap fonksiyonları test edildi (ortalama maliyet, kısmi/tam satış, gerçekleşen K/Z elle doğrulandı; fazla satış ve tarih sırası hataları; karar kuralları; atomik kayıt, yedek, bozuk dosya). `app.py` ayrıca sahte (taklit) Streamlit ve sahte Yahoo verisiyle baştan sona çalıştırıldı: kayıt, reddedilen fazla satış, tutarsız silmenin reddi, geçerli silme, bozuk dosya, boş portföy ve Canlı Plan senaryoları geçti.
- **Gerçek Streamlit arayüzünde (düğmeler, formlar, görünüm) denenmedi:** test ortamında Streamlit kurulu değildi, taklit ortam yerleşimi ve tıklamayı sınamaz. İlk çalıştırmada şunlara bakın: Portföy sekmesinde işlem ekleme, elle fiyat formu, silme; Canlı Plan'da Uygula, ±1 adım, Yahoo değerleri. Hata çıkarsa mesajı paylaşın.
- **Pozisyon uyarı kuralları (çık / ilave / kâr al) geçmişte sınanmadı:** mantıkları günlük sinyal kurallarına ve risk disiplinine dayanır, kârlılıkları kanıtlanmış değildir. Telegram uyarıları bu kuralları olduğu gibi kullanır; `uyari_gecmis.csv` zamanla bu sınama için veri toplar.
- Önceki sürümlerde: hesaplama fonksiyonları ve arayüz sentetik veriyle test edildi (hatasız açılış, tarama, parametre taraması, tüm ayar seçenekleri, grafikler gerçek tarayıcıda).
- Canlı Yahoo verisi (5 dk, günlük, XU100, `.info` temel veri) ve Google News adresi henüz denenmedi.
- Rastgele veride bile parametre taramasının sınama ortalaması şans eseri pozitif çıkabiliyor (az işlem): sonuçları hata payıyla okuyun.

## Veri kaynağı araştırması (21.11.2026)

Amaç: gecikmesiz BIST verisi. Kullanıcı Midas hesabını kapatmış, aracı kurumu Fiba Yatırım. Bulgular:

- **Fiba Yatırım (kullanılan kurum):** Fibabanka'nın Borsa Market sayfasına göre hisse işlemleri Fibabanka mobil ve internet bankacılığından yapılıyor; yatırım hesabı olanlar Piyasalar sekmesinde canlı veriyi görüyor, hesabı olmayanlar 15 dk gecikmeli görüyor. Fibayatırım sayfası ayrıca Fibayatırım Mobile, İnternet Şubesi ve Piyasa Veri Ekranları'nı sayıyor. İki sayfada da API ve TradingView entegrasyonundan söz edilmiyor; yani bu kanallar doğrulanamadı. Güncel durum için Fiba Yatırım müşteri hizmetlerine sorulmalı.
- **Midas:** Hesap kapatıldığı için konu dışı; resmi veri API'si de bulunamamıştı.
- **BIST lisansı:** Anlık veri lisanslıdır; ücretsiz kaynakların neredeyse hepsi ~15 dk gecikmelidir (Yahoo, borsapy'nin varsayılanı, Bürküt, borsa-api).
- **borsapy (Python kütüphanesi):** yfinance benzeri API. BIST fiyatlarını TradingView WebSocket üzerinden alır; varsayılan ~15 dk gecikmeli. Anlık veri için TradingView hesabıyla kimlik doğrulama gerekir (kütüphane `set_tradingview_auth` sunuyor). Kişisel/eğitim amaçlı.
- **TradingView:** BIST canlı verisi ücretli paketle (BIST Mixed paketi 2020'de duyurulmuştu; güncel fiyat teyit edilmeli) ya da bazı aracı kurumların (örn. İnfo Yatırım, Osmanlı Yatırım, PhillipCapital Türkiye) TradingView entegrasyonunda **hacimsiz** ücretsiz canlı veriyle gelir. Fiba Yatırım'ın bu listede olduğu doğrulanmadı.
- **Önemli çelişki:** ORB planının RVOL filtresi ve VWAP hesabı hacim ister. Hacimsiz canlı veri fiyatı çözer ama bu iki hesabı bozar.

Öneri: Önce hızlı giriş paneliyle Fiba ekranından elle giriş (karar sayıları zaten tavan, taban, fiyat). Anlık otomatik veri istenirse en gerçekçi yol, TradingView'da hacimli BIST canlı verisine abone olup borsapy ile kimlik doğrulamalı çekmektir; bu denenmeden kesin söylenemez.

**Ek (28.11.2026), kullanıcının aktardığı ve doğrulanmamış bilgiler:** Bürküt (`burkut` paketi, ücretsiz katman, aylık kredi limiti, JSON/DataFrame çıktısı), `borsapy`/`tvDatafeed` (TradingView; resmî değil), `isyatirimhisse` (İş Yatırım, temettü/bedelsiz düzeltmeleri Yahoo'dan tutarlı olabilir), istfin (ücretli). Bunların hiçbiri bu ortamdan doğrulanmadı. Değerlendirme: ücretsiz kaynakların hepsi ~15 dk gecikmeli, program günlük mumla çalıştığı için bu sorun değil; asıl ölçüt düzeltilmiş fiyat, geçmiş uzunluğu ve kredi limiti. İş Yatırım'ın doğrudan sayfa çağrısı gerçek veriyle çalışıyor (yukarıya bakın).

## Bilinen sınırlar

- **v1.16:** Trend çizgisinin gelecek bölgedeki zamanları tahminidir (resmî tatiller bilinmez; gün içinde seans 10:00-18:00 varsayılır). Çizgi kalınlığının alt sınırı 1 px'tir. Grafikten tıklayarak seçmenin gerçek tarayıcıda çalışıp çalışmadığı doğrulanmadı; çalışmazsa "Çizgiler" listesi kullanılır ve ipucu satırı en yakın çizginin mesafesini yazar.
- **v1.15:** Trend çizgileri yalnızca o tarayıcıda saklanır (`localStorage`); başka bilgisayarda/tarayıcıda görünmez, tarayıcı verisi silinirse gider, yedeği yoktur; bot ve kurallar kullanmaz. Yalnızca fiyat bölmesinde ve yalnızca trend çizgisi vardır (yatay/dikey çizgi, fiyat etiketi, geri al/ileri al yok; hatalı çizgi seç + sil ile giderilir). Çizgi seçme hassasiyeti 8 px'tir. Dokunmatik ekran denenmedi. Streamlit'in iframe'i `localStorage`'ı engellerse araç çubuğunda uyarı çıkar ve çizgiler yenilemede kaybolur; bu olursa kayıt sunucu tarafına (dosya) taşınmalıdır.
- **v1.14:** "Görünür" kutusu yalnızca grafiği etkiler, kuralları kapatmaz. Uzunluk/eşik değişikliği tüm sinyalleri, backtest'i, aday taramasını ve Telegram metinlerini değiştirir; periyotları geçmiş sonuca bakarak ayarlamak **geçmişe uydurma** riski taşır (varsayılan değerler dışında kanıtımız yok). SMA14/SMA50 kurallara girmez. Mesajlardaki Türkçe ekler (EMA50'nin) ayarlanan sayıya uymayabilir. `plan_grafik_ciz` ayarlardan etkilenmez. Panel gerçek Streamlit'te denenmedi.
- **v1.9:** Portföy tablosundaki ▲/▼ bugünkü değişime göredir (bir önceki kapanışa karşı); Yahoo ~15 dk gecikmeli olduğundan seans içinde Fiba ekranıyla küçük fark olabilir. Renkler yalnızca ana portföy tablosunda ve K/Z kutusunun yüzdesinde; özet tablosu ve kartlarda yok.

- **v1.8:** iz süren stop önerisi, kendi stop'unuzu girmediğiniz pozisyonlarda yalnızca %5 üstü kârda (maliyete çekme) gelir. Günlük özet yalnızca açık pozisyonları kapsar (izleme listesi için `/durum`). İşlem saati bilgi amaçlıdır, hesaba girmez. Özet de aday taraması gibi bilgisayar açık ve `uyari.py` çalışırken yapılır.

- **Otomatik aday taraması (v1.7):** yalnızca `uyari.py` çalışırken ve bilgisayar açıkken yapılır; kapalıysa o günün taraması atlanır, haber verilmez. 18:30'dan sonra açılırsa aynı gün içinde hemen yapılır, ertesi güne kalmaz. Resmi tatil takvimi yok: tatilde mum bayat olduğu için mesaj gönderilmez. Tarama sırasında (1-3 dk) bot komutlara cevap vermez. Yarım gün seanslarında (arife) 18:30 uygun olmayabilir; çıkan mum bugüne aitse yine de çalışır.

- Yahoo verisi ~15 dk gecikmeli; canlı fiyat Fiba Yatırım ekranından elle girilir (hızlı giriş paneli).
- ~60 günlük 5 dk veri: hisse başına 20-30 işlem, istatistiksel güç düşük.
- Yahoo'nun BIST temel verileri eksik/çarpık olabilir; KAP ile teyit gerekir.
- SAT sinyali yalnızca elindekiler için çıkış uyarısıdır, açığa satış önerilmez.
- İzleme listesi artık `hisseler.txt` dosyasında kalıcıdır (uygulama oturum başında okur; Telegram'dan değişiklik yaptıysanız sayfayı yenileyin). Elle girilen Canlı Plan değerleri oturumla sınırlıdır (sayfa yenilenince Yahoo değerine döner). Portföy dosyada kalıcıdır.
- Portföy: işlem düzeltme yalnızca kod/yön/lot/fiyat/tarih/komisyonu değiştirir (stop/hedef ayrı formda). Bedelsiz/bölünme, temettü ve nakit hareketleri işlenmiyor (bedelsizde lot ve maliyet şimdilik işlem ekleyerek düzeltilemez). Ağırlıklar kenar çubuktaki "Toplam Kasanız"a göre; nakit takibi yok. Uyarılar günlük kapanışa dayanır; gün içi sert harekette fiyatı elle girin. Fiyat alınamazsa o hissede K/Z sıfır sayılır ve uyarı üretilmez.
- Elle girilen canlı fiyat yalnızca plan hesabına girer; RVOL, VWAP ve grafikler hâlâ Yahoo verisindendir.
- Araştırma: yalnızca **alım yönlü** dönüş kuralları sınanır (tepe/SAT kuralları, Bollinger üst bant, RSI 70 henüz sınanmıyor). Uzun geçmişte üçlü dip dönüşü hisse başına az sayıda işlem üretir; "belirsiz" sonuç sık çıkabilir. Enflasyonlu dönem sonuçları çarpıtabilir (bu yüzden endekse göre fazla getiri kullanılır). Gösterge sonucu kâr garantisi değildir.
- BEKLE kararı günlük kapanışa dayanır; gün içinde elle fiyat girmezseniz uyarı bir önceki kapanışa göredir.
- Momentum (10) yalnızca grafikte görsel göstergedir; fiyat farkı (TL) olduğundan hisseler arası kıyaslanamaz, karar kurallarına bağlı değildir ve sınanmamıştır.
- **İş Yatırım verisi (28.11.2026):** resmî API değil (sayfanın kendi çağrısı); açılış fiyatı yok (Open = önceki kapanış); `Volume` TL tutarıdır (Yahoo lot × kapanışla birebir tuttu); fiyatlar büyük olasılıkla temettüye göre düzeltilmiş (Yahoo `Close` düzeltilmemiş), bu yüzden eski günlerde ve ex-tarihine yakın günlerde gerçek işlem fiyatından düşük görünebilir.
- **Telegram uyarıları:** bilgisayar uykuda/kapalıysa, elektrik kesilirse (pil bozuk) veya `uyari.py` penceresi kapatılırsa kontrol durur; haber verilmez (kalp atışı mesajı bilinçli olarak yok). Windows güncellemesi gece yeniden başlatırsa program kendiliğinden açılmaz. Uyku ayarı "Hiçbir zaman" yapıldı (28.11.2026). Gün içi kontroller (11:00, 14:00) o anki mumla hesaplanır ve kapanışta değişebilir; durum gün içinde değişip geri dönerse peş peşe iki bildirim gelebilir. Yalnızca günlük kapanışa dayalı kurallar; gün içi ORB planı ve elle fiyat girişi Telegram uyarılarına girmez. Telegram mesajları uçtan uca şifreli değildir. Yahoo kaynaklı fiyat ~15 dk gecikmelidir; Telegram uyarısı işlem emri değildir, işlemi Fiba'da siz yaparsınız. Aynı anda iki `uyari.py` çalıştırmayın (Telegram 409 hatası verir). Uygulama kasa/risk ayarlarını `uyari_ayar.json`'a yalnızca siz uygulamayı açınca yazar. Resmi tatil takvimi yok: tatilde son mum bugüne ait olmadığından bildirim üretilmez.
- **Aday taraması (v1.5/v1.6):** BIST 100 listesi çeyreklik değişir (`EVREN` 01.10.2026-31.12.2026'ya göredir; 01.01.2027'de `evren.txt` ile güncelleyin). Tarama eşzamanlıdır: 1-3 dk sürerken bot başka komuta ve zamanlı kontrole bakmaz. Yahoo toplu istekte hız sınırına takılabilir; çok hissede veri gelmezse sonuca "eksik" uyarısı eklenir. Simülasyon geçmiş günleri karıştırır (volatilite kümelenmesi, haber ve piyasa şoku yok; gün başı boşluğu stop'u atlasa bile stopta çıkılmış sayılır, hafif iyimser). Süzgeçte asgari kazanç/risk oranı v1.13'ten beri 1,2'dir (`MIN_KR`). Yüzün üstünde hisse taranınca tesadüfen iyi görünenler çıkar; sinyal türü "trend içi geri çekilme" geçmişte sınanmamıştır. Aday listesi AL emri değil, ön elemedir. İzleme listesi (BIST 100 dışındakiler) taranmaz; elde tutulanlar v1.6'dan beri taranır.

## Yapılacaklar

**Son adım (v1.14):** gösterge ayar sistemi ve SMA14/SMA50 eklendi, EMA50 aynen kaldı; mantık sahte Streamlit/grafik ile sınandı, gerçek ekranda denenmedi. **Önceki (v1.13):** aday süzgecine kazanç/risk ≥ 1,2 eklendi. **Sıradaki:** `gunluk_backtest`'e trend içi geri çekilme kuralını da ekleyip iki sinyal türünü ayrı ölçmek (v1.17 adayı).

- [ ] **v1.16 ilk açılış:** dört `.py` dosyasını kopyala, uygulamayı yeniden başlat; trend çizgisi çiz (varsayılan 1 px, sağa 20 bar gelecek bölgeye uzar); çizgiye grafikten tıkla: seçilmezse ipucu satırındaki "en yakın N px" değerini bildir; "Çizgiler" listesinden seç, kalınlığı/tipi/ileri uzatmayı değiştir; **↩ Son çizgiyi sil**, **Tümünü sil → Evet/Vazgeç** dene; sayfayı yenile (F5) ve çizgilerin kalıp kalmadığına bak
- [ ] **v1.15 ilk açılış:** dört `.py` dosyasını kopyala, uygulamayı yeniden başlat; Grafik sekmesinde ✏️ **Trend çizgisi** düğmesine bas, iki muma tıkla (tepe/dip yakınında mıknatıs); çizgi göründüğünde **sayfayı yenile (F5)**: çizgi kaldıysa kalıcılık çalışıyor; kalmadıysa araç çubuğunda "Tarayıcı kaydı kapalı" yazar, bunu bildir (kayıt sunucu dosyasına taşınır). Ayrıca farklı zaman dilimine (5 dk / günlük) geçince çizginin ortak göründüğünü, 🗑 Seçili ve Tümünü sil'in çalıştığını kontrol et
- [ ] **v1.14 ilk açılış:** `analiz.py`, `uyari.py`, `app.py`, `aday.py` dosyalarını kopyala, uygulamayı ve botu yeniden başlat; kenar çubuğunda **Gösterge Ayarları**'nı aç: bir göstergeyi kapat/aç, bir rengi değiştir, **Kaydet**; Grafik sekmesinde değişikliği gör; **Varsayılan** ile geri dön. EMA50/CCI değerlerinin Telegram mesajlarında değişmediğini (varsayılanda) kontrol et. Sorun olursa `gosterge_ayar.json`'u silmek varsayılana döndürür
- [x] **İlk gerçek çalıştırma yapıldı (28.11.2026):** Telegram, `/yardim`, `/durum`, zamanlı kontrol çalışıyor. Hâlâ bakılacak: uygulamayı bir kez açıp kasa/risk ayarının eşitlenmesi, ilk günlerde bildirim yoğunluğu
- [ ] **v1.7 ilk gerçek çalıştırma:** dosyaları kopyala, `Uyari_Baslat.bat`'ı yeniden başlat, `python uyari.py --aday-gonder` ile bir deneme yap, ertesi iş günü 18:30'da mesajın kendiliğinden gelmesine bak; `uyari_gecmis.csv`'de `aday` satırlarını kontrol et
- [ ] **v1.11:** Portföy tablosunda Alış fiyatları ve Alış maliyeti sütunlarını Fiba'daki kayıtla karşılaştır; üstteki kutuların ve özet tablosunun da Türkçe biçime geçmesi istenirse yapılacak
- [ ] **v1.9 ilk açılış:** `app.py`'yi kopyala, Portföy sekmesindeki tabloda renk ve okları kontrol et (koyu/açık temada okunuyor mu), "Bugün (%)" sütununu Fiba ekranıyla karşılaştır
- [ ] **v1.8 ilk gerçek çalıştırma:** dört kod dosyasını kopyala, botu yeniden başlat, `python uyari.py --ozet-gonder` ile özeti dene, uygulamada Portföy → AL formunda Saat alanını dene, stop girdiğin bir pozisyonda iz süren stop mesajına bak
- [ ] **Sonraki sürüm adayı:** özet tablosuna ve kartlara da renk, kısmi kâr almanın tek tıkla kaydı, özet mesajına izleme listesi satırı, iz süren stop için % bazlı (örn. zirveden %8) seçenek
- [ ] Sorun yaşanırsa: günlük "kalp atışı" mesajı ve açılışta kendiliğinden başlatma (Görev Zamanlayıcı / Başlangıç klasörü; BIOS'ta elektrik gelince açılma ayarı)
- [ ] Uyarı geçmişini (`uyari_gecmis.csv`) birkaç hafta topladıktan sonra "uyarı verdiği gün ne oldu" değerlendirmesi
- [ ] Telegram: komutla alım/satım kaydı ve stop/hedef girişi (şimdilik yalnızca uygulamadan)
- [ ] Canlı veriyle ilk çalıştırma ve hata kontrolü (hızlı giriş formu, Portföy sekmesi ve Momentum bölmesi dahil)
- [ ] Listedeki hisselerde Geçmiş Test + eğitim/sınama sonuçlarına bakıp işe yaramayanları çıkarma
- [ ] Kâğıt üzerinde (kayıt tutarak) en az birkaç hafta deneme, ardından küçük lotla gerçek deneme
- [ ] Kısmi kâr alma (örn. 1R'de %50) simülasyonu
- [ ] Portföy: bedelsiz/bölünme ve temettü işlemleri; nakit takibi; kısmi kâr almanın tek tıkla kaydı
- [ ] Pozisyon uyarı kurallarının (stop = önceki 5 gün dibi, ilave koşulları, yeni BEKLE kuralı ve 2 kapanış/%3 sınırları) geçmiş veride sınanması
- [ ] Araştırma: SAT yönlü kurallar (üst bant, RSI 70, CCI +100 dönüşü), "bu hissenin en tutarlı göstergesi"ni Canlı Plan koşullarına bağlama
- [ ] Araştırma sonuçlarını dosyaya kaydetme (şu an 6 saat önbellek)
- [x] İş Yatırım bağlantı testi yapıldı (28.11.2026): alan adları doğru, tarih biçimi hatası düzeltildi (yukarıya bakın). Açık kalanlar: düzeltilmiş fiyat seçeneğinin adresi, açılış fiyatı gerekiyorsa Yahoo ile birleştirme
- [x] `kaynak_karsilastir.py` gerçek veriyle çalıştırıldı (28.11.2026), sonuç yukarıda
- [ ] Temettü düzeltmesi varsayımını `karsilastirma.csv`'deki basamaklarla teyit etme; hibrit veri kararını verme (güncel: Yahoo/Bürküt, uzun geçmiş: İş Yatırım)
- [ ] Düzeltmeden sonra Araştırma sekmesini yeniden çalıştırma (eski İş Yatırım sonuçları tarih hatası yüzünden güvenilmezdi); 6 saatlik önbellek için uygulamayı yeniden başlatın
- [ ] Veri katmanı: önbellekli, yedekli (Bürküt/İş Yatırım ana, Yahoo yedek) tek fonksiyon; Yahoo çağrılarını ona yönlendirme; hacim birimi (TL → lot) dönüşümü
- [ ] Bürküt: paket dokümanı/örnek kodla kullanım, kredi tüketimi ve geçmiş uzunluğu testi (anahtar ayrı dosyada)
- [x] `aday.py` entegrasyonu tamamlandı (v1.5, 28.11.2026): `EVREN`, `gunluk_simulasyon`, `/aday`. Açık kalan: gerçek veriyle ilk çalıştırma (`python uyari.py --aday`), tarama süresi ve elenme sebeplerine bakma
- [ ] BIST 100 listesini her çeyrek güncelleme (sonraki: 01.01.2027; `evren.txt` veya `analiz.EVREN`) ve ilk seferde resmî Borsa İstanbul listesiyle karşılaştırma
- [x] Aday süzgecine asgari kazanç/risk oranı eklendi (v1.13, 1,2; gerekirse 1,5'e çıkar)
- [ ] `gunluk_backtest`'e trend içi geri çekilme kuralı; günlük AL sinyaline hacim teyidi (önce ölçülmeli)
- [ ] Aday taramasını isteğe bağlı olarak uygulamaya (Tarayıcı sekmesi) ve zamanlı Telegram özetine (kapanış sonrası) taşıma; taramayı ayrı iş parçacığına alma (bot tarama sırasında cevap verebilsin)
- [ ] Gerçek Yahoo verisiyle Araştırma sekmesinin ilk çalıştırması; ASELS ve TUPRS'ın sonuçlarına bakma
- [ ] Anlık veri kaynağına karar: TradingView hacimli BIST paketi + borsapy denemesi (maliyet ve kapsam teyidi gerekir)
- [ ] Momentum: göreli momentum (hisse − BIST 100, yüzde) ve Araştırma sekmesinde "momentum filtresi geçmişte fark yaratmış mı" sınaması; Tarayıcıda momentuma göre sıralama
- [ ] Mobil: telefondan grafiğe ihtiyaç yok (Fiba'dan bakılıyor); karar bilgisi Telegram'dan geliyor. Uygulamanın kendisini telefondan açmak gerekirse Tailscale/bulut seçeneği değerlendirilir

## Uyarı

Bu yazılım kâr garantisi vermez ve yatırım tavsiyesi değildir. Gün içi işlem yapanların çoğu para kaybeder.

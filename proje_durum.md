# Proje Durumu

Önceki notlar: `MD FILES/proje_durum.md`

## 30.12.2026
- Portföy sekmesindeki `None` kutuları: neden `app.py` içindeki `satirlar.append({...}),` satırının sonundaki virgül. `.streamlit/config.toml` ile Streamlit magic kapatıldı.
- Telegram seans kilidi: `seans.py` + `uyari_calistir.py`. Otomatik mesajlar yalnızca hafta içi 09:55–18:15 TSİ; elle tetikleme ve Telegram komut cevapları serbest. Workflow ve `Uyari_Baslat.bat` `uyari_calistir.py` çalıştırır.
- Workflow cron satırı hâlâ eski (`*/5 7-15 * * 1-5`). İstenen: `55 6 * * 1-5`, `*/5 7-14 * * 1-5`, `0-10/5 15 * * 1-5`.
- `python uyari.py` doğrudan çalıştırılırsa seans kilidi devreye girmez.
- Açık konu: 18:30 aday taraması ve 18:45 portföy özeti seans dışında kaldığı için gönderilmez. Resmi tatiller kontrol edilmiyor.
- Grafik: güncel gün mumu, `Son / Kapanış` başlığı ve mavi `Son` çizgisi `grafik_guncel.py` içinde.
- **BEKLİYOR:** `Grafik_Guncelle.bat` bir kez çalıştırılmalı (`app.py`’ye 4 satır ekleyip push eder). Çalıştırılana kadar grafik değişmez.

# Proje Durumu

Önceki notlar: `MD FILES/proje_durum.md`

## 30.12.2026
- Portföy sekmesindeki `None` kutuları: neden `app.py` içindeki `satirlar.append({...}),` satırının sonundaki virgül. `.streamlit/config.toml` ile Streamlit magic kapatıldı.
- Telegram seans kilidi: `seans.py` + `uyari_calistir.py`. Otomatik mesajlar yalnızca hafta içi 09:55–18:15 TSİ; elle tetikleme ve Telegram komut cevapları serbest. `Uyari_Baslat.bat` artık `uyari_calistir.py` çalıştırır.
- **BEKLİYOR:** `.github/workflows/bist_telegram.yml` GitHub bağlantısından güncellenemedi. Bulut taraması hâlâ `uyari.py` çalıştırıyor (kilitsiz). Yapılacak: komut `python uyari_calistir.py --once`; cron `55 6 * * 1-5`, `*/5 7-14 * * 1-5`, `0-10/5 15 * * 1-5`.
- `python uyari.py` doğrudan çalıştırılırsa seans kilidi devreye girmez.
- Açık konu: 18:30 aday taraması ve 18:45 portföy özeti seans dışında kaldığı için gönderilmez. Resmi tatiller kontrol edilmiyor.

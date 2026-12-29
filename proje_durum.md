# Proje Durumu

Önceki notlar: `MD FILES/proje_durum.md`

## 30.12.2026
- Portföy sekmesindeki `None` kutuları: neden `app.py` içindeki `satirlar.append({...}),` satırının sonundaki virgül. `.streamlit/config.toml` ile Streamlit magic kapatıldı.
- Telegram seans kilidi: `seans.py` + `uyari_calistir.py`. Otomatik mesajlar yalnızca hafta içi 09:55–18:15 TSİ; elle tetikleme ve Telegram komut cevapları serbest. Workflow ve `Uyari_Baslat.bat` `uyari_calistir.py` çalıştırır.
- Workflow cron satırı hâlâ eski (`*/5 7-15 * * 1-5`). İstenen: `55 6 * * 1-5`, `*/5 7-14 * * 1-5`, `0-10/5 15 * * 1-5`.
- `python uyari.py` doğrudan çalıştırılırsa seans kilidi devreye girmez.
- Açık konu: 18:30 aday taraması ve 18:45 portföy özeti seans dışında kaldığı için gönderilmez. Resmi tatiller kontrol edilmiyor.
- Grafik: güncel gün mumu, `Son / Kapanış` başlığı ve mavi `Son` çizgisi `grafik_guncel.py` içinde.
- `Grafik_Guncelle.bat` çalıştırıldı; `app.py` grafik modülüne bağlı.
- `Son` çizgisi ince ve kesikli (`lineWidth: 1`, `lineStyle: 2`, `#2563eb`), commit `ddf718d`. Ekranda hâlâ kalın görünüyorsa Streamlit Cloud’dan "Reboot app" yapılmalı (eski modül bellekte kalmış olabilir).
- Trend çizgileri hesaba özel: `trend_kullanici.py` (`grafik_guncel.py` yükler). Kayıt anahtarı doğrulanmış e-postadan üretilir; eski ortak çizgiler bir kez `trading@newsletter.vestawood.eu` hesabına `trend_kullanici.json` içine taşınır. Yayında etkili olması için "Reboot app" gerekir.
- Bulutta yeni çizimler yalnızca kullanıcının tarayıcısında saklanır (cihazlar arası eşitlenmez).
- `trend_cizgileri.json` `.gitignore`’a eklendi ama depoda hâlâ izleniyor (herkese açık).
- Güvenlik (`auth_db.py`): kayıt formu artık Supabase oturumu dönmeden giriş saymıyor (admin e-postası yazarak admin planı alınabiliyordu). Kontrol edilmeli: Supabase’de "Confirm email" açık olsun; `user_profiles` RLS kuralları kullanıcının kendi `plan` alanını değiştirmesini engellesin.
- Güvenlik (`auth_db.py`): kayıt formu `trading@newsletter.vestawood.eu` adresiyle yeni üyeliği reddeder. Onaysız kayıt (oturum yok) giriş saymaz, e-posta onayı bildirimi gösterir. Form engeli doğrudan Supabase API kaydını kapsamaz; bu hesabın Supabase’de kayıtlı ve onaylı olduğu kontrol edilmeli.

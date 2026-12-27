# Streamlit Community Cloud Dağıtım Rehberi (Türkçe)

**Dosya:** `d:\2- clime-uygulamalari\fibabanka\MD FILES\cloud_deploy_rehberi.md`  
**Amaç:** `app.py`'yi GitHub aracılığıyla Streamlit Community Cloud'a dağıtım adımları.  
**Durum:** Dağıtım hazırlığı tamamlandı; GitHub'a push edilmeden önce bu rehberi okuyun.

---

## 1. Ön Koşullar

- GitHub hesabınız olmalı
- Streamlit Community Cloud hesabınız olmalı ([streamlit.io/cloud](https://streamlit.io/cloud))
- FibaBanka terminali ve Telegram botunuz (token + chat_id) hazır olmalı

---

## 2. GitHub Repository Oluşturma

1. [github.com](https://github.com)'da yeni bir **public** repository oluşturun (örn. `bist-trading-v3`).
2. Aşağıdaki dosyaları repository'ye yükleyin (root dizininde):

```
d:\2- clime-uygulamalari\fibabanka\
├── app.py                      ← Ana Streamlit uygulaması (v3 Tarama sekmesi dahil)
├── analiz.py                   ← Analiz motoru (v3 sinyal + backtest fonksiyonları)
├── aday.py                     ← Aday tarama motoru (v3 modu dahil)
├── uyari.py                    ← Telegram botu (v3_daily_scan + v3_pozisyon_kontrol)
├── portfoy.json                ← Kullanıcı portföyü (boş veya mevcut)
├── portfoy_backup.json         ← Portföy yedeği
├── hisseler.txt                İzleme listesi
├── gosterge_ayar.json          Gösterge ayarları
├── uyari_ayar.json             Uyarı ayarları
├── telegram_ayar.json          ← GİT'HERİYE YÜKLEMEYIN (.gitignore'da gizli)
├── requirements.txt            ← Python bağımlılıkları (streamlit, yfinance, numpy, pandas)
├── BIST_Analiz.bat             Yerel başlatma betiği
├── Uyari_Baslat.bat            ← DÜZELTİLDİ: doğru klasör yolu
├── .gitignore                  Gizli dosyalar
├── .clineignore                Cline gizli dosyalar
└── MD FILES/                   Dokümantasyon klasörü
```

### `.gitignore` içeriği (zaten mevcut):

```
telegram_ayar.json
portfoy.json
*.bak
*.rar
proje_durum-eski.md
proje_durum.md
__pycache__/
*.pyc
.vscode/
.idea/
.DS_Store
BACKTEST_FILES/
```

> **Önemli:** `telegram_ayar.json` ve `portfoy.json` **hiçbir zaman** GitHub'a yüklenmemelidir. Bu dosyalar yerel kalır; Streamlit Cloud'da `st.secrets` üzerinden yapılandırılacaktır.

---

## 3. Streamlit Cloud'da Secrets Yapılandırması

Streamlit Cloud panelinizde, uygulamanızın **Settings → Secrets** sekmesine şu içeriği ekleyin:

```toml
[telegram]
token = "123456789:AAHxxxxxxxxxxxxxxxxxxxxxxx"
chat_id = "123456789"

[APP_PASSWORD]
APP_PASSWORD = "sizin-guclu-sifreniz"
```

| Alan | Açıklama |
|------|----------|
| `telegram.token` | Telegram BotFather'dan aldığınız bot token'ı |
| `telegram.chat_id` | Kendi sohbet kimliğiniz (botunuza /start yazdıktan sonra öğrenilir) |
| `APP_PASSWORD` | Uygulama giriş şifreniz (en az 8 karakter önerilir) |
| `PORTFOY_JSON` | Portföy verileri JSON formatında (örnek: `{"islemler": [], "hedefler": {}}`). Cloud'da portfoy.json dosyası olmadığında bu kullanılır. |

> **Not:** `telegram_ayar.json` ve `portfoy.json` dosyaları Streamlit Cloud'da **olmayacaktır**. `uyari.py`'daki `telegram_hazirla()` fonksiyonu, dosya yoksa otomatik olarak `st.secrets["telegram"]` okur. `app.py`'daki portföy yükleyici de `portfoy.json` yoksa `st.secrets["PORTFOY_JSON"]` okur.

---

## 4. Streamlit Cloud'a Bağlama

1. [share.streamlit.io](https://share.streamlit.io) adresine gidin ve GitHub hesabınızla giriş yapın.
2. **"Create a new app"** düğmesine tıklayın.
3. Aşağıdaki bilgileri doldurun:
   - **Repository:** `kullanici-adiniz/bist-trading-v3` (veya oluşturduğunuz repo adı)
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. **"Deploy!"** düğmesine tıklayın.
3-5 dakika içinde uygulamanız canlı olacaktır.

---

## 5. Telefondan Kullanım

Dağıtım tamamlandıktan sonra Streamlit size bir URL verecektir (örn. `https://kullanici-adiniz-bist-trading-v3-app-xyz.streamlit.app`).

1. Bu URL'i telefonunuzun tarayıcısından açın.
2. `APP_PASSWORD` olarak belirlediğiniz şifreyle giriş yapın.
3. **🎯 v3 Tarama** sekmesine gidin ve BIST 100 taramasını çalıştırın.
4. AL adayı olan hisseleri FibaBanka terminalinizde manuel olarak alabilirsiniz.
5. Alış yaptıktan sonra **📥 v3 Pozisyon Kaydı** bölümünden portfoyunuza ekleyin.
6. Sonraki günlerde `uyari.py` (Telegram botu) +2R kısmi çıkış, EMA25 izleme ve stop uyarılarını size Telegram ile iletecektir.

> **Not:** Telegram botu (`uyari.py`) Streamlit Cloud'da çalışmaz (sürekli çalışan bir işlem gerektirir). Telegram bildirimleri için `uyari.py`'yi yerel bir bilgisayarda (veya bir VPS'de) çalıştırıklarınızda tutmalısınız. Streamlit Cloud sadece `app.py` arayüzünü barındırır.

---

## 7. Yerel Çalışma (Geliştirme)

Yerel bilgisayarınızda çalıştırmak için:

```bash
cd d:\2- clime-uygulamalari\fibabanka
streamlit run app.py
```

Yerelde `st.secrets` dosyası yok olduğundan şifre kilidi **devre dışı kalır** (kullanılabilir değil). Telegram botu için `telegram_ayar.json` dosyası kullanılır.

---

## 8. Geliştirme Notları (SaaS İçin)

Mevcut yapı tek kullanıcılıdır. Çok kullanıcılı (SaaS) hale getirmek için:

1. `portfoy.json` → PostgreSQL veritabanı (kullanıcı bazlı portföyler)
2. `telegram_ayar.json` → Veritabanında şifrelenmiş token/chat_id saklama
3. Kullanıcı kimlik doğrulama (OAuth2 / JWT)
4. Plan bazlı sınırlamalar (free/premium)

Bu aşamalar henüz uygulanmamıştır; mevcut yapı kişisel kullanıma uygundur.

---

## 9. Sorun Giderme

| Sorun | Çözüm |
|-------|-------|
| Uygulama açılmıyor | `requirements.txt`'da `streamlit` ve `yfinance` sürümlerini kontrol edin; Streamlit Cloud logs'una bakın |
| Telegram bildirim gelmiyor | `st.secrets["telegram"]` içindeki token ve chat_id'yi kontrol edin; botu Telegram'da başlattığınızdan emin olun |
| Şifre kilidi çıkmıyor | Streamlit Cloud'da `secrets.toml` içinde `APP_PASSWORD` tanımlı olduğundan emin olun |
| v3 tarama sonucu yok | Piyasa rejimi zayıf olabilir (XU100 EMA50 altı) veya filtreler çok sıkı |

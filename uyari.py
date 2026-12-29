"""BIST uyarı programı (v1.30): izleme listesindeki ve portföydeki hisseleri günlük kurallarla kontrol eder,
durum değişince Telegram'a yazar; Telegram'dan gelen komutlara (/durum, /portfoy, /ekle ...) cevap verir.

Streamlit gerektirmez. Çalıştırma: Uyari_Baslat.bat (veya `python uyari.py`). Kapatırsanız kontrol de durur.
  python uyari.py            sürekli çalış (zamanlı kontrol + komut dinleme)
  python uyari.py --test     Telegram'a deneme mesajı gönderir ve çıkar
  python uyari.py --simdi    bir kontrol turunu hemen çalıştırır (bildirim gönderir) ve çıkar
  python uyari.py --aday     aday taramasını çalıştırır, sonucu yalnızca ekrana yazar (Telegram'a göndermez) ve çıkar
  python uyari.py --aday-gonder  aday taramasını hemen çalıştırır ve sonucu Telegram'a gönderir, çıkar (v1.7 denemesi)
  python uyari.py --ozet-gonder  günlük portföy özetini hemen Telegram'a gönderir, çıkar (v1.8 denemesi)
Program açıkken hafta içi her gün kapanıştan sonra aday taraması (varsayılan 18:30, v1.7) ve günlük portföy özeti
(varsayılan 18:45, v1.8) kendiliğinden Telegram'a gelir. Saatler uyari_ayar.json → "aday_saati", "ozet_saati".

Veri Yahoo Finance günlük mumlarıdır (~15 dk gecikmeli). Gün içi (v1.12): elde tutulan hisseler için EMA50 altı çıkış uyarısı ve ORB giriş/stop uyarısı
(uygulamadaki ORB kurallarıyla aynı). Diğer sinyaller günlük kapanışa dayalıdır (Bollinger + CCI + RSI). Yatırım tavsiyesi değildir.
"""
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

import analiz as A

# CHAT_ID_GLOBAL_FIX
import os as _os2, json as _json2
chat_id = _os2.environ.get("TG_CHAT_ID", "").strip()
if not chat_id and _os2.path.exists("telegram_ayar.json"):
    try:
        chat_id = str(_json2.load(open("telegram_ayar.json", encoding="utf-8")).get("chat_id", "")).strip()
    except Exception:
        pass

# GITHUB_ACTIONS_SUPPORT
import os as _os, json as _json
if _os.environ.get("TG_BOT_TOKEN") and _os.environ.get("TG_CHAT_ID"):
    with open("telegram_ayar.json", "w", encoding="utf-8") as _f:
        _json.dump({
            "token": _os.environ["TG_BOT_TOKEN"].strip(),
            "chat_id": _os.environ["TG_CHAT_ID"].strip(),
            "aktif": True
        }, _f, ensure_ascii=False, indent=2)
if _os.environ.get("PORTFOY_JSON"):
    with open("portfoy.json", "w", encoding="utf-8") as _f:
        _f.write(_os.environ["PORTFOY_JSON"])


# Streamlit secrets entegrasyonu (yalnızca Streamlit Cloud'da gerekli;
# yerel konsol çalıştırmasında import edilmemeyi sağlar)
try:
    import streamlit as st
    _HAS_STREAMLIT = True
except Exception:
    _HAS_STREAMLIT = False

KLASOR = os.path.dirname(os.path.abspath(__file__))
HISSELER_YOLU = os.path.join(KLASOR, "hisseler.txt")
PORTFOY_YOLU = os.path.join(KLASOR, "portfoy.json")
AYAR_YOLU = os.path.join(KLASOR, "uyari_ayar.json")
TELEGRAM_YOLU = os.path.join(KLASOR, "telegram_ayar.json")
DURUM_YOLU = os.path.join(KLASOR, "uyari_durum.json")
GECMIS_YOLU = os.path.join(KLASOR, "uyari_gecmis.csv")
GECMIS_JSON_YOLU = os.path.join(KLASOR, "uyari_gecmis.json")
EVREN_YOLU = os.path.join(KLASOR, "evren.txt")      # isteğe bağlı: varsa taranacak evren bu dosyadır (aday taraması)

ARASTIRMA_OMRU = 6 * 3600          # sn: portföy için gösterge araştırması önbelleği
VERI_OMRU = 240                    # sn: günlük veri önbelleği
EYLEM_KARARLARI = {"CIK", "BEKLE", "KAR_AL", "AZALT", "ILAVE"}
KARAR_SIRA = {"CIK": 0, "BEKLE": 1, "KAR_AL": 2, "AZALT": 3, "ILAVE": 4, "TUT": 5, "VERI_YOK": 6}


# ------------------------------------------------------------------ yardımcılar
def simdi_tr():
    """Makinenin saat dilimine bakmadan Türkiye saati (UTC+3)."""
    return datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=3)


def log(*parca):
    metin = f"[{simdi_tr():%d.%m %H:%M:%S}] " + " ".join(str(p) for p in parca)
    try:
        print(metin, flush=True)
    except UnicodeEncodeError:
        print(metin.encode("ascii", "replace").decode(), flush=True)


def tl(x, ondalik=0):
    return f"{x:,.{ondalik}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fiyat_yaz(x):
    return tl(x, 2)


def json_oku(yol, varsayilan):
    try:
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return varsayilan
    except Exception as e:
        log(f"UYARI: {os.path.basename(yol)} okunamadı ({e}); varsayılan kullanılıyor.")
        return varsayilan


def json_yaz(yol, veri):
    A._atomik_yaz(yol, json.dumps(veri, ensure_ascii=False, indent=2))


# ------------------------------------------------------------------ Telegram
def _satirlara_bol(blok, sinir):
    parcalar, simdiki = [], ""
    for satir in blok.split("\n"):
        if len(simdiki) + len(satir) + 1 > sinir and simdiki:
            parcalar.append(simdiki.rstrip("\n"))
            simdiki = ""
        simdiki += satir + "\n"
    if simdiki.strip():
        parcalar.append(simdiki.rstrip("\n"))
    return parcalar


def mesaj_bol(metin, sinir=3800):
    """Telegram sınırı (4096) için metni böler. Önce boş satırla ayrılmış bloklara (bir hisse = bir blok) göre böler,
    böylece bir hissenin açıklaması iki mesaja yarım kalmaz; tek blok sınırı aşarsa satırlara göre böler."""
    parcalar, simdiki = [], ""
    for blok in str(metin).split("\n\n"):
        for kucuk in ([blok] if len(blok) <= sinir else _satirlara_bol(blok, sinir)):
            if simdiki and len(simdiki) + 2 + len(kucuk) > sinir:
                parcalar.append(simdiki)
                simdiki = kucuk
            else:
                simdiki = simdiki + "\n\n" + kucuk if simdiki else kucuk
    if simdiki.strip():
        parcalar.append(simdiki)
    return parcalar


class Telegram:
    """Yalnızca standart kütüphane (urllib). Anahtar hiçbir çıktıya yazılmaz."""

    def __init__(self, token, chat_id):
        self.token, self.chat_id = token, chat_id

    def _temizle(self, metin):
        return str(metin).replace(self.token, "***") if self.token else str(metin)

    def _istek(self, metod, params, zaman_asimi=30):
        adres = f"https://api.telegram.org/bot{self.token}/{metod}"
        veri = urllib.parse.urlencode(params).encode()
        with urllib.request.urlopen(urllib.request.Request(adres, data=veri), timeout=zaman_asimi) as r:
            return json.loads(r.read().decode("utf-8"))

    def gonder(self, metin, chat_id=None):
        """Uzun metni böler. Döner: tümü gitti mi."""
        hedef = chat_id or self.chat_id
        parcalar = mesaj_bol(metin)
        tamam = True
        for p in parcalar:
            try:
                cevap = self._istek("sendMessage", {"chat_id": hedef, "text": p})
                if not cevap.get("ok"):
                    log("Telegram gönderim reddedildi:", self._temizle(cevap))
                    tamam = False
            except Exception as e:
                log("Telegram gönderilemedi:", self._temizle(e))
                tamam = False
        return tamam

    def guncellemeler(self, offset=None, bekleme=20):
        params = {"timeout": bekleme, "allowed_updates": json.dumps(["message"])}
        if offset is not None:
            params["offset"] = offset
        try:
            cevap = self._istek("getUpdates", params, zaman_asimi=bekleme + 15)
        except Exception as e:
            log("Telegram okunamadı:", self._temizle(e))
            return None
        return cevap.get("result", []) if cevap.get("ok") else None


_TOKEN_DESEN = re.compile(r"^\d+:[\w-]{20,}$")


def _token_temizle(ham):
    """Boşluk, tırnak, <> ve baştaki 'bot' önekini (api adresinden kopyalayınca gelir) atar."""
    t = str(ham or "").strip().strip("\"'<> ")
    return t[3:] if t.lower().startswith("bot") and t[3:4].isdigit() else t


def telegram_hazirla(interaktif=True):
    """telegram_ayar.json'u okur; yoksa şablon oluşturur. chat_id yoksa (konsolda) sizden onay alarak bulur.
    Streamlit Cloud'da dosya yoksa st.secrets["telegram"] (token, chat_id) kullanılır."""
    ayar = json_oku(TELEGRAM_YOLU, None)

    # Dosya yoksa (örn. Streamlit Cloud) st.secrets["telegram"] fallback'ına geç
    if ayar is None and _HAS_STREAMLIT:
        try:
            secrets = st.secrets.get("telegram", None)
            if secrets:
                ayar = {
                    "token": secrets.get("token", ""),
                    "chat_id": secrets.get("chat_id", None),
                }
                log("telegram_ayar.json bulunamadı; Streamlit secrets['telegram'] kullanılıyor.")
            else:
                log("telegram_ayar.json bulunamadı ve st.secrets['telegram'] da tanımlı değil.")
        except Exception as e:
            log(f"st.secrets okunamadı: {e}")

    if ayar is None:
        json_yaz(TELEGRAM_YOLU, {"token": "", "chat_id": None})
        log(f"{os.path.basename(TELEGRAM_YOLU)} oluşturuldu. İçindeki \"token\" alanına BotFather'ın verdiği anahtarı "
            f"yapıştırıp programı yeniden başlatın.")
        return None
    token = _token_temizle(ayar.get("token", ""))
    if not _TOKEN_DESEN.match(token):
        ad = os.path.basename(TELEGRAM_YOLU)
        if not token:
            log(f"{ad} içindeki \"token\" alanı BOŞ. BotFather'ın verdiği anahtarı (123456789:AAH... gibi) girmeniz gerekiyor.")
        else:
            log(f"{ad} içindeki \"token\" biçimi hatalı ({len(token)} karakter; 123456789:AAH... gibi olmalı). "
                f"Başında/sonunda fazla karakter veya eksik kopyalama olabilir.")
        if not (interaktif and sys.stdin and sys.stdin.isatty()):
            return None
        token = _token_temizle(input("Anahtarı şimdi yapıştırıp Enter'a basın (boş bırakırsanız çıkılır): "))
        if not _TOKEN_DESEN.match(token):
            log("Anahtar boş veya biçimi hatalı; kaydedilmedi.")
            return None
        json_yaz(TELEGRAM_YOLU, {**ayar, "token": token})
        log(f"Anahtar {ad} dosyasına kaydedildi.")
    chat_id = ayar.get("chat_id")
    tg = Telegram(token, chat_id)
    if chat_id:
        return tg
    # chat_id bulma: botun gördüğü özel sohbetler
    log("Sohbet kimliği (chat_id) henüz kayıtlı değil. Telegram'da bota /start yazdığınızdan emin olun.")
    guncel = tg.guncellemeler(bekleme=0)
    if guncel is None:
        log("Bota ulaşılamadı: anahtarı ve internet bağlantısını kontrol edin.")
        return None
    adaylar = {}
    for g in guncel:
        m = g.get("message") or {}
        c = m.get("chat") or {}
        if c.get("type") == "private" and c.get("id"):
            adaylar[c["id"]] = " ".join(x for x in (c.get("first_name"), c.get("last_name")) if x) or c.get("username", "?")
    if not adaylar:
        log("Bot henüz hiç mesaj görmemiş. Telegram'da botu açıp /start yazın, sonra programı yeniden başlatın.")
        return None
    if len(adaylar) > 1 or not interaktif or not sys.stdin or not sys.stdin.isatty():
        log("Birden fazla kişi bota yazmış veya onay verilemiyor; chat_id'yi telegram_ayar.json'a elle yazın:",
            ", ".join(f"{k} ({v})" for k, v in adaylar.items()))
        return None
    (cid, ad), = adaylar.items()
    cevap = input(f"Bota yazan kişi: {ad} (kimlik {cid}). Bu sizsiniz, uyarılar bu sohbete gitsin mi? (e/h): ").strip().lower()
    if cevap not in ("e", "evet", "y", "yes"):
        log("İptal edildi.")
        return None
    json_yaz(TELEGRAM_YOLU, {**ayar, "chat_id": cid})
    log("chat_id kaydedildi.")
    return Telegram(token, cid)


# ------------------------------------------------------------------ veri
_veri_onbellek = {}
_arastirma_onbellek = {}
_hesap_imza = [None]          # gösterge uzunluk/eşik ayarı değişince araştırma önbelleği temizlenir


def gunluk_veri(kod, taze=False):
    """Yahoo günlük mumlar (2 yıl). Hata/boş: (None, sebep). Kısa süreli bellek önbelleği."""
    simdi = time.time()
    if not taze and kod in _veri_onbellek and simdi - _veri_onbellek[kod][0] < VERI_OMRU:
        return _veri_onbellek[kod][1], ""
    try:
        df = A.yahoo_gecmis(kod, "2y", "1d")
        if df is None or df.empty:
            return None, "veri yok"
        df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
        if len(df) < 60:
            return None, f"yetersiz veri ({len(df)} gün)"
    except Exception as e:
        return None, str(e)[:120]
    _veri_onbellek[kod] = (simdi, df)
    return df, ""


def dip_durumu(kod):
    """Dip-dönüşü kuralının bu hissedeki uzun geçmiş sonucu (uyuyor/uymuyor/belirsiz/None). Portföy kararına girer.
    Uygulamadaki Araştırma sekmesiyle aynı hesap: önce İş Yatırım, olmazsa Yahoo 'max'."""
    simdi = time.time()
    imza = A.gosterge_hesap_imzasi()
    if _hesap_imza[0] != imza:
        _arastirma_onbellek.clear()
        _hesap_imza[0] = imza
    if kod in _arastirma_onbellek and simdi - _arastirma_onbellek[kod][0] < ARASTIRMA_OMRU:
        return _arastirma_onbellek[kod][1]
    sonuc = None
    try:
        dl = None
        d, _ = A.isy_gunluk(kod)
        if d is not None:
            dl = d
        else:
            h = A.yahoo_gecmis(kod, "max", "1d")
            if not h.empty:
                dl = h[["Open", "High", "Low", "Close", "Volume"]].dropna()
        if dl is not None and not dl.empty:
            _, goz = A.gosterge_arastir(dl)
            if goz:
                sonuc = {"dip_durum": goz["durum"]["birlesim"]}
    except Exception as e:
        log(f"{kod}: gösterge araştırması yapılamadı ({str(e)[:100]})")
    _arastirma_onbellek[kod] = (simdi, sonuc)
    return sonuc


def _endeks_df():
    """BIST 100 günlük mumları (göreceli zayıflık kriteri için); alınamazsa None."""
    try:
        return gunluk_veri("XU100")[0]
    except Exception:
        return None


def risk_carpani(ayar):
    """BIST 100 oynaklığına göre risk çarpanı (uygulamadaki 'otomatik risk' ile aynı)."""
    if not ayar.get("otomatik_risk", True):
        return 1.0
    df, _ = gunluk_veri("XU100")
    try:
        nabiz = A.piyasa_nabzi(df) if df is not None else None
        return float(nabiz["carpan"]) if nabiz else 1.0
    except Exception:
        return 1.0


# ------------------------------------------------------------------ portföy ve karar
def _supabase_portfoy():
    """Supabase user_portfolios tablosundan admin portföyünü çeker.
    user_profiles'a bağımlı değildir; doğrudan REST üzerinden user_portfolios sorgulanır.
    Env'de SUPABASE_URL/SUPABASE_KEY yoksa None döner."""
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = (os.getenv("SUPABASE_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_ANON_KEY", "")).strip()
    if not url or not key:
        return None, "Supabase ortam değişkenleri tanımlı değil"

    is_jwt = key.startswith("eyJ")

    def _headers(with_auth):
        h = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "apikey": key,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if with_auth:
            h["Authorization"] = "Bearer " + key
        return h

    req_url = url.rstrip("/") + "/rest/v1/user_portfolios?select=user_id,portfoy_data"
    # Primary: eyJ -> with auth; sb_secret_ / sb_publishable_ -> without auth
    # 401/403 aldığında diğer kombinasyonu deneyin (fallback).
    attempts = [is_jwt, not is_jwt]
    last_err = ""
    for with_auth in attempts:
        try:
            headers = _headers(with_auth)
            req = urllib.request.Request(req_url, headers=headers, method="GET")
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            rows = data or []
            for row in rows:
                pf = row.get("portfoy_data")
                if isinstance(pf, dict) and (pf.get("islemler") or pf.get("pozisyonlar")):
                    return pf, ""
            if rows:
                return None, "user_portfolios'ta portfoy_data yok"
            return None, "user_portfolios'ta satır yok"
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            if e.code not in (401, 403):
                return None, f"Supabase HTTP hatası: {e.code} {e.reason}"
            # 401/403: diğer header kombinasyonuyla tekrar dene
            continue
        except Exception as e:
            return None, str(e)[:140]
    return None, "Supabase kimlik doğrulama hatası (" + last_err + ")"


def acik_pozisyonlar():
    """Döner: (açık pozisyonlar {kod: {lot, maliyet, ...}}, hedefler, hata metni)."""
    pf = None
    hata = ""
    try:
        pf = A.portfoy_yukle(PORTFOY_YOLU)
    except Exception as e:
        hata = f"portfoy.json okunamadı ({e})"
    if not isinstance(pf, dict) or not (pf.get("islemler") or pf.get("pozisyonlar")):
        pf_sb, sb_hata = _supabase_portfoy()
        if isinstance(pf_sb, dict) and (pf_sb.get("islemler") or pf_sb.get("pozisyonlar")):
            pf = pf_sb
            hata = ""
        else:
            hata = hata or sb_hata or "portföy verisi bulunamadı"
    if not isinstance(pf, dict):
        return {}, {}, hata or "portföy verisi bulunamadı"
    poz, _, hata_pf = A.portfoy_hesapla(pf.get("islemler", []))
    acik = {k: v for k, v in poz.items() if v["lot"] > 0}
    return acik, pf.get("hedefler", {}), ("; ".join(hata_pf[:2]) if hata_pf else hata)


def seviyeler(df):
    """Açıklamalarda kullanılan fiyat seviyeleri: EMA12, EMA50, Bollinger orta/üst/alt bant, önceki 5 günün dibi."""
    c = df["Close"]
    orta, ust, alt, _ = A.bollinger(c)
    return {"ema12": float(A._ema(c, A.ema_n(False)).iloc[-1]),         # anahtar adları sabit; uzunluk gosterge_ayar.json'dan
            "ema50": float(A._ema(c, A.ema_n(True)).iloc[-1]),
            "orta": float(orta.iloc[-1]), "ust": float(ust.iloc[-1]), "alt": float(alt.iloc[-1]),
            "dip5": float(df["Low"].iloc[-6:-1].min())}


def satis_gecmisi():
    """Portföydeki her hissenin SON satışı: {kod: {Tarih, Lot, Satış, K/Z (TL), K/Z (%)}}. Okunamazsa boş."""
    try:
        pf = A.portfoy_yukle(PORTFOY_YOLU)
        _, kapanan, _ = A.portfoy_hesapla(pf["islemler"])
    except Exception:
        return {}
    son = {}
    for k in kapanan:                                    # kronolojik sıra: sonuncusu kalır
        son[k["Hisse"]] = k
    return son


def son_alislar():
    """Portföydeki her hissenin SON alışı: {kod: {tarih, saat}} (saat yoksa boş). Okunamazsa boş."""
    try:
        pf = A.portfoy_yukle(PORTFOY_YOLU)
    except Exception:
        return {}
    son = {}
    for t in sorted(pf["islemler"], key=lambda x: (str(x["tarih"]), int(x["id"]))):
        if t.get("yon") == "AL":
            son[t["kod"]] = {"tarih": t["tarih"], "saat": t.get("saat", "")}
    return son


def alim_plani(df, fiyat, ayar, carpan):
    """AL sinyalinde örnek plan: stop = önceki 5 günün dibi, hedef = Bollinger orta bandı, lot = risk/ağırlık sınırına göre."""
    stop = float(df["Low"].iloc[-6:-1].min())
    risk = fiyat - stop
    if risk <= 0:
        return None
    kasa = float(ayar["kasa"])
    max_kayip = kasa * float(ayar["risk_yuzde"]) / 100 * carpan
    lot = int(max(0, min(max_kayip // risk, kasa // fiyat, kasa * float(ayar["tek_hisse_yuzde"]) / 100 // fiyat)))
    orta = float(A.bollinger(df["Close"])[0].iloc[-1])
    hedef = orta if orta > fiyat else None
    return {"stop": stop, "hedef": hedef, "lot": lot, "risk_tl": lot * risk, "risk_pct": risk / fiyat * 100,
            "tutar": lot * fiyat}


def gecmis_json_oku():
    try:
        with open(GECMIS_JSON_YOLU, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        log(f"UYARI: {os.path.basename(GECMIS_JSON_YOLU)} okunamadı ({e}); boş kullanılıyor.")
        return {}


def gecmis_json_yaz(veri):
    try:
        A._atomik_yaz(GECMIS_JSON_YOLU, json.dumps(veri, ensure_ascii=False, indent=2))
    except Exception as e:
        log(f"{os.path.basename(GECMIS_JSON_YOLU)} yazılamadı: {e}")


def alert_kaydedildi_mi(kod, signal_type, bugun):
    veri = gecmis_json_oku()
    anahtar = f"{bugun.isoformat()}:{kod}:{signal_type}"
    return anahtar in veri


def alert_kaydet(kod, signal_type, bugun):
    veri = gecmis_json_oku()
    anahtar = f"{bugun.isoformat()}:{kod}:{signal_type}"
    veri[anahtar] = {"kod": kod, "signal_type": signal_type, "tarih": bugun.isoformat()}
    try:
        from datetime import timedelta as _td
        cutoff = (bugun - _td(days=7)).isoformat()
        veri = {k: v for k, v in veri.items() if v.get("tarih", "") >= cutoff}
    except Exception:
        pass
    gecmis_json_yaz(veri)


def projected_rvol(df, simdi=None):
    """Intraday time-adjusted relative volume.
    BIST seans saatleri (10:00-18:10 TRT, 490 dakika) içinde günlük kümülatif hacmi
    (490 / max(geçen_dakika, 15)) oranında ölçekleyip 20 günlük ortalama hacme böler.
    18:10 sonrası gerçek daily_rvol döner.
    """
    simdi = simdi or simdi_tr()
    if simdi.weekday() >= 5:
        return A.daily_rvol(df)
    saat_dakika = simdi.hour * 60 + simdi.minute
    if 600 <= saat_dakika <= 1090:          # 10:00-18:10 TRT
        elapsed = saat_dakika - 600
        scale = 490.0 / max(elapsed, 15)
        v = df["Volume"].astype(float)
        if len(v) < 21:
            return None
        onceki_ort = v.iloc[-21:-1].mean()   # önceki 20 gün (bugün hariç)
        if onceki_ort <= 0 or np.isnan(onceki_ort):
            return None
        bugun = float(v.iloc[-1])
        return float(bugun * scale / onceki_ort)
    return A.daily_rvol(df)


def sinyal_3_katmani(df, kod, prvol):
    """3-tier breakout / trend sinyal tespiti.
    Döner: (tier_etiket, signal_dict) ya da None.
    Tier 1: ⚡ ERKEN KIRILIM / EMA50 GEÇİŞİ
    Tier 2: 🚀 HACİMLİ KIRILIM AL
    Tier 3: ✅ TREND / DİP DÖNÜŞ AL
    Overbought: ⚠️ AŞIRI ALIM / KOVALAMA (RSI>76 veya %B>1.25)
    """
    if df is None or len(df) < 60:
        return None
    c = df["Close"].astype(float)
    h = df["High"].astype(float)
    fiyat = float(c.iloc[-1])
    prev_fiyat = float(c.iloc[-2])

    _, _, _, pctb = A.bollinger(c)
    cc = A.cci(df)
    rr = A.rsi(c)
    ema12 = A._ema(c, A.ema_n(False))
    ema50 = A._ema(c, A.ema_n(True))

    pb = float(pctb.iloc[-1])
    cci_val = float(cc.iloc[-1])
    rsi_val = float(rr.iloc[-1])
    ema12_now = float(ema12.iloc[-1])
    ema12_prev = float(ema12.iloc[-2])
    ema50_now = float(ema50.iloc[-1])

    atr_series = A.atr14_daily(df, 14)
    atr_val = float(atr_series.iloc[-1]) if len(atr_series) > 0 and not pd.isna(atr_series.iloc[-1]) else 0.0
    stop = fiyat - 1.5 * atr_val if atr_val > 0 else None
    hedef = fiyat + 2.0 * (fiyat - stop) if stop else None

    sig = {
        "kod": kod, "fiyat": fiyat, "rvol": prvol,
        "rsi": rsi_val, "cci": cci_val, "pb": pb,
        "stop": stop, "hedef": hedef, "atr": atr_val,
    }

    if rsi_val > 76 or pb > 1.25:
        sig["etiket"] = "⚠️ AŞIRI ALIM / KOVALAMA"
        sig["tier"] = "OVERBOUGHT"
        return ("OVERBOUGHT", sig)

    _, orta_bb, _, _ = A.bollinger(c)
    bb_mid = float(orta_bb.iloc[-1])
    if (fiyat > ema50_now and prev_fiyat <= ema50_now * 1.01 and
            ema12_now > ema12_prev and fiyat > bb_mid and
            prvol is not None and prvol >= 1.10 and
            45 <= rsi_val <= 70):
        sig["etiket"] = "⚡ ERKEN KIRILIM / EMA50 GEÇİŞİ"
        sig["tier"] = "TIER1"
        return ("TIER1", sig)

    high_20 = float(h.iloc[-20:].max())
    if (fiyat > ema50_now and ema12_now > ema12_prev and
            (pb >= 0.95 or fiyat >= high_20 * 0.995) and
            prvol is not None and prvol >= 1.15 and
            48 <= rsi_val <= 74 and cci_val > 90):
        sig["etiket"] = "🚀 HACİMLİ KIRILIM AL"
        sig["tier"] = "TIER2"
        return ("TIER2", sig)

    esik = A.cci_esik()
    if ema12_now > ema50_now:
        cci_prev = float(cc.iloc[-2])
        if cci_prev <= -esik and cci_val > -esik:
            sig["etiket"] = "✅ TREND / DİP DÖNÜŞ AL"
            sig["tier"] = "TIER3"
            return ("TIER3", sig)

    return None


def _traffic_light(rvol, rsi, stop=None, hedef=None, fiyat=None):
    """Traffic-light ve Türkçe kural özeti döner: (işaret, başlık, özet)."""
    # 🔴 KIRMIZI: fiyat stop/EMA50 altında ya da RSI < 40
    if (rsi is not None and rsi < 40) or (stop is not None and fiyat is not None and fiyat <= stop):
        return ("🔴", "KIRMIZI IŞIK — DOKUNMA / RİSKLİ BÖLGE",
                "Trend zayıf veya stop seviyesine yakın. Şu aşamada dokunma, risk yüksek.")
    # 🟢 YEŞİL: RVOL >= 1.5 ve 45 <= RSI <= 70
    if (rvol is not None and rvol >= 1.5) and (rsi is not None and 45 <= rsi <= 70):
        return ("🟢", "YEŞİL IŞIK — KADEMELİ ALIM UYGUN",
                "Teknik koşullar ve hacim güçlü, RSI sağlıklı bölgede. Kademeli giriş değerlendirilebilir.")
    # 🟡 SARI: RSI > 70 ya da RVOL < 1.4
    if rsi is not None and rsi > 70:
        return ("🟡", "SARI IŞIK — ÇOK YÜKSELDİ / DİKKATLİ İZLE",
                "Fiyat kısa vadede çok yükseldi (RSI aşırı alım bölgesinde). Tepeden yakalanmamak için geri çekilme beklenebilir.")
    if rvol is not None and rvol < 1.4:
        return ("🟡", "SARI IŞIK — ÇOK YÜKSELDİ / DİKKATLİ İZLE",
                "Kırılım başlangıcı var ancak hacim henüz tam desteklemiyor. Teyit için izlemede kal.")
    # Varsayılan: sarı (dikkatli izle)
    return ("🟡", "SARI IŞIK — ÇOK YÜKSELDİ / DİKKATLİ İZLE",
            "Kırılım başlangıcı var ancak teyit bekleniyor. Izlemede kalın.")


def aksiyon_alarmı(tg, kod, fiyat, rvol, rsi, cci, pb, stop, hedef, etiket, tur, chat_id=None, bugun=None):
    """Eylem gerektiren bir sinyal için temiz, eylem odaklı Telegram mesajı gönderir.
    Aynı (gün, kod, sinyal_türü) kombinasyonu bir kez gönderilir.
    Her mesaja trafik ışığı ve Türkçe kural özeti eklenir.
    """
    if bugun is None:
        bugun = simdi_tr().date()
    if alert_kaydedildi_mi(kod, tur, bugun):
        return False
    rvol_txt = f"{rvol:.2f}x" if rvol is not None else "n/a"
    stop_txt = f"{stop:.2f} TL" if stop is not None else "–"
    hedef_txt = f"{hedef:.2f} TL" if hedef is not None else "–"
    işaret, başlık, özet = _traffic_light(rvol, rsi, stop=stop, fiyat=fiyat)
    msg = (
        f"{etiket}\n"
        f"{kod} | Fiyat: {fiyat_yaz(fiyat)} TL\n"
        f"RVOL: {rvol_txt} | RSI: {rsi:.0f} | CCI: {cci:.0f} | %B: {pb:.2f}\n"
        f"Stop (ATR 1.5×): {stop_txt} | Hedef (2R): {hedef_txt}\n"
        f"{işaret} {başlık}\n{özet}\n"
        f"{GECIKME_NOTU}"
    )
    ok = tg.gonder(msg, chat_id=chat_id) if chat_id else tg.gonder(msg)
    if ok:
        alert_kaydet(kod, tur, bugun)
        gecmis_yaz(kod, tur, tur, f"{etiket}: {fiyat_yaz(fiyat)}")
    return ok


def degerlendir(ayar, tazele=False):
    """Tüm izlenen ve elde tutulan hisseleri değerlendirir.
    Döner: {'izlenen': [satır], 'elde': [satır], 'hatalar': [(kod, sebep)], 'portfoy_hata': str, 'carpan': float}.
    Satır: {kod, fiyat, tarih (son mum), durum (kısa anahtar), ...}"""
    liste = A.liste_yukle(HISSELER_YOLU) or []
    acik, hedefler, pf_hata = acik_pozisyonlar()
    carpan = risk_carpani(ayar)
    kasa = float(ayar["kasa"])
    max_kayip = kasa * float(ayar["risk_yuzde"]) / 100 * carpan
    cik_kom = float(ayar["maliyet_yuzde"]) / 100
    izlenen, elde, hatalar = [], [], []
    satislar = satis_gecmisi()
    alislar = son_alislar()
    for kod in acik:
        df, sebep = gunluk_veri(kod, tazele)
        if df is None:
            hatalar.append((kod, sebep))
            continue
        v = acik[kod]
        ort = v["maliyet"] / v["lot"]
        fiyat = float(df["Close"].iloc[-1])
        hd = hedefler.get(kod, {})
        q = A.pozisyon_karari(df, v["lot"], ort, fiyat, kasa, float(ayar["tek_hisse_yuzde"]), max_kayip,
                              hd.get("stop"), hd.get("hedef"), cik_kom, dip_durumu(kod), ayar.get("ufuk", "orta_uzun"), _endeks_df())
        deger = v["lot"] * fiyat
        elde.append({"kod": kod, "fiyat": fiyat, "tarih": df.index[-1].date(), "lot": v["lot"], "ort": ort,
                     "deger": deger, "kz_tl": deger * (1 - cik_kom) - v["maliyet"], "q": q, "durum": q["karar"],
                     "sev": seviyeler(df), "hedef": hd.get("hedef"), "son_alis": alislar.get(kod),
                     "onceki": float(df["Close"].iloc[-2]) if len(df) > 1 else fiyat})
    for kod in liste:
        if kod in acik:
            continue
        df, sebep = gunluk_veri(kod, tazele)
        if df is None:
            hatalar.append((kod, sebep))
            continue
        g = A.gunluk_sinyal(df)
        if g is None:
            hatalar.append((kod, "sinyal hesaplanamadı"))
            continue
        fiyat = float(df["Close"].iloc[-1])
        satir = {"kod": kod, "fiyat": fiyat, "tarih": df.index[-1].date(), "g": g, "durum": g["tetik"],
                 "sev": seviyeler(df), "satis": satislar.get(kod)}
        if g["tetik"] == "AL":
            satir["plan"] = alim_plani(df, fiyat, ayar, carpan)
        izlenen.append(satir)
    satilan_disarda = [k for k in satislar if k not in liste and k not in acik]
    return {"izlenen": izlenen, "elde": elde, "hatalar": hatalar, "portfoy_hata": pf_hata, "carpan": carpan,
            "satilan_disarda": satilan_disarda}


# ------------------------------------------------------------------ metinler
def plan_satirlari(s):
    p = s.get("plan")
    if not p:
        return ""
    hedef = f", hedef (orta bant) {fiyat_yaz(p['hedef'])}" if p["hedef"] else ""
    lot = (f" Örnek: {p['lot']} lot ≈ {tl(p['tutar'])} TL, stop'ta en çok {tl(p['risk_tl'])} TL kayıp." if p["lot"] > 0
           else " Risk/ağırlık sınırlarınıza göre lot çıkmıyor (stop uzak veya limit dolu).")
    return f"\n   Stop {fiyat_yaz(p['stop'])} (önceki 5 günün dibi, fiyata %{p['risk_pct']:.1f} uzak){hedef}.{lot}"


def elde_metni(e, ayrinti=True):
    q = e["q"]
    ust = (f"{e['kod']}: {e['lot']} lot, ort. maliyet {fiyat_yaz(e['ort'])}, güncel {fiyat_yaz(e['fiyat'])}, "
           f"değer {tl(e['deger'])} TL, K/Z {tl(e['kz_tl'])} TL (%{q['kz_yuzde']:+.1f}), ağırlık %{q['agirlik']:.1f}")
    kar = f"\n   {q['etiket']}"
    if not ayrinti:
        return ust + kar
    ek = f" Önerilen stop: {fiyat_yaz(q['onerilen_stop'])}." if q.get("onerilen_stop") else ""
    stop = "" if q["karar"] in ("CIK", "BEKLE") or q.get("stop") is None else f" Stop: {fiyat_yaz(q['stop'])} ({q['stop_kaynak']})."
    return f"{ust}{kar}\n   {q['aciklama']}{ek}{stop}"


def izlenen_metni(s):
    g = s["g"]
    ust = f"{s['kod']} {fiyat_yaz(s['fiyat'])}: {g['etiket']}"
    if s["durum"] == "AL":
        return f"{ust}\n   {g['aksiyon']}{plan_satirlari(s)}"
    return ust


def _emojisiz(metin):
    return re.sub(r"^[^\w]+", "", str(metin)).strip()


def _tarih_yaz(t):
    t = str(t)[:10].split("-")
    return ".".join(reversed(t)) if len(t) == 3 else str(t)


ISIK_ACIKLAMA = ("Işıklar: 🟢 alınabilir / uygun · 🟡 bekle, hazırlan · 🟠 dikkat, kovalama · "
                 "🔴 çık / uzak dur · ⚪ nötr")


def izlenen_detay(s):
    """Elde OLMAYAN hisse için: ışık + durum + 'şimdi ne yapmalı, ne zaman girilir, ne olursa vazgeçilir'."""
    g, sv, f, t = s["g"], s.get("sev") or {}, s["fiyat"], s["durum"]
    kod, cci_, pb = s["kod"], g["cci"], g["pctb"]
    y = fiyat_yaz
    orta, ema12, ema50, dip5 = sv.get("orta"), sv.get("ema12"), sv.get("ema50"), sv.get("dip5")
    ek, eu, esik = A.ema_adi(False), A.ema_adi(True), A.cci_esik()       # metinlerdeki EMA adı ve CCI eşiği ayara göre
    isik, ne, giris, uzak = "⚪", "Bekleyin.", "", ""
    if t == "AL":
        isik, baslik = "🟢", "ALINABİLİR: " + _emojisiz(g["etiket"]).replace("AL: ", "")
        ne = g["aksiyon"]
        giris = plan_satirlari(s).strip()
        stop = (s.get("plan") or {}).get("stop", dip5)
        uzak = f"Fiyat {y(stop)} (stop) altına inerse sinyal bozulur; o zaman girmeyin." if stop else ""
    elif t == "TREND":
        yakin = pb >= 0.8
        isik = "🟠" if yakin else "🟡"
        baslik = "GÜÇLÜ TREND, ÜST BANDA YAKIN: kovalama" if yakin else "YÜKSELİŞ TRENDİ: giriş için erken"
        ne = "Elinizde değil. Şimdilik yeni alım için acele etmeyin: trend yukarı ama giriş noktası bu değil."
        alt_sev = sorted(x for x in (orta, ema12) if x and x < f)
        if not alt_sev:
            bolge = f"orta banda / {ek}'ye"
        elif abs(alt_sev[-1] - alt_sev[0]) < 0.01:
            bolge = y(alt_sev[0])
        else:
            bolge = f"{y(alt_sev[0])} – {y(alt_sev[-1])}"
        giris = (f"Fiyatın {bolge} civarına geri çekilmesi, CCI'ın sıfırı yukarı geçmesi (şu an {cci_:.0f}) ve günün "
                 f"yükselişle kapanması. O zaman AL sinyali gelir, bot haber verir.")
        uzak = f"Kapanış {eu}'nin ({y(ema50)}) altına inerse trend bozulur; o zaman da beklemeye devam." if ema50 else ""
    elif t == "ASIRI_ALIM":
        isik, baslik = "🟠", "ÜST BANT: kovalama"
        ne = "Elinizde değil. Fiyat pahalı bölgede, yeni alım için erken."
        giris = (f"Orta banda ({y(orta)}) geri çekilip CCI'ın sıfırı yukarı geçmesi ya da dip dönüşü sinyali." if orta
                 else "Geri çekilme ve CCI sıfır dönüşü.")
        uzak = f"CCI +{esik} altına inip kapanış düşerse yükseliş yorulabilir; o zaman da girmeyin."
    elif t == "IZLE":
        isik = "🟡"
        baslik = ("DİPTE: dönüş bekle" if cci_ < -esik else "ALT BANDA YAKIN: dönüş teyidi yok")
        ne = "Elinizde değil. Düşen hisseyi şimdi almayın; satış baskısının bittiği henüz belli değil."
        giris = f"CCI'ın -{esik} üstüne çıkması (şu an {cci_:.0f}) ve günün yükselişle kapanması: AL sinyali gelir."
        uzak = (f"Önceki 5 günün dibi ({y(dip5)}) altında kapanış gelirse dönüş zayıflar; sinyal gelene kadar uzak durun."
                if dip5 else "")
    elif t == "SAT":
        isik, baslik = "🔴", "DÜŞÜŞ / TREND BOZULDU: uzak dur"
        ne = (f"Sinyal: {_emojisiz(g['etiket'])}. Elinizde olmadığı için yapılacak bir şey yok; "
              f"açığa satış önerilmez, beklemek yeterli.")
        giris = (f"Yeni AL sinyali (CCI -{esik} üstüne dönüş + yükselen kapanış)"
                 + (f" ya da fiyatın {eu}'nin ({y(ema50)}) üstüne dönüp CCI'ın sıfırı yukarı geçmesi" if ema50 else "")
                 + " gelene kadar bekleyin.")
        uzak = "Düşen hisseye 'ucuz' diye girmeyin; dönüş onayı şart."
    else:
        isik, baslik = "⚪", "NÖTR: net sinyal yok"
        if ema50 and f < ema50:
            giris = (f"Fiyat {eu}'nin ({y(ema50)}) altında, trend aşağı. Dip dönüşü sinyali (CCI -{esik} üstüne dönüş + "
                     f"yükselen kapanış) gelirse küçük lotla düşünülür.")
        else:
            giris = (f"CCI'ın sıfırı yukarı geçmesi (şu an {cci_:.0f}) trend içi AL sinyali verebilir."
                     if ema50 else "Dip dönüşü veya trend içi geri çekilme sinyali.")
            uzak = f"Kapanış {eu}'nin ({y(ema50)}) altına inerse yükseliş görünümü bozulur." if ema50 else ""
    satir = [f"{isik} {kod} {y(f)}: {baslik}",
             f"   CCI {cci_:.0f}, RSI {g['rsi']:.0f}, %B {pb:.2f} (0 = alt bant, 1 = üst bant)",
             f"   Şimdi: {ne}"]
    if giris:
        satir.append(f"   {'Plan' if t == 'AL' else 'Ne zaman girilir'}: {giris}")
    if uzak:
        satir.append(f"   {'Vazgeç' if t == 'AL' else 'Uzak dur / vazgeç'}: {uzak}")
    v = s.get("satis")
    if v:
        degisim = (f / float(v["Satış"]) - 1) * 100
        satir.append(f"   Son satışınız: {_tarih_yaz(v['Tarih'])}, {v['Lot']} lot @ {y(float(v['Satış']))}, "
                     f"K/Z {tl(float(v['K/Z (TL)']))} TL (%{float(v['K/Z (%)']):+.1f}). "
                     f"Fiyat satıştan beri %{degisim:+.1f}.")
    return "\n".join(satir)


def elde_detay(e):
    """Elde tutulan hisse için: karar + 'ne zaman çıkılır, ne zaman kâr alınır, neye dikkat'."""
    q, sv, f = e["q"], e.get("sev") or {}, e["fiyat"]
    y = fiyat_yaz
    satir = [f"{e['kod']}: {e['lot']} lot, ort. maliyet {y(e['ort'])}, güncel {y(f)}, değer {tl(e['deger'])} TL, "
             f"K/Z {tl(e['kz_tl'])} TL (%{q['kz_yuzde']:+.1f}), ağırlık %{q['agirlik']:.1f}",
             f"   {q['etiket']}", f"   {q['aciklama']}"]
    sa = e.get("son_alis")
    if sa:
        satir.insert(1, f"   Son alış: {_tarih_yaz(sa['tarih'])}" + (f" {sa['saat']}" if sa.get("saat") else ""))
    if q.get("onerilen_stop"):
        satir.append(f"   Önerilen stop: {y(q['onerilen_stop'])}.")
    if q["karar"] not in ("CIK", "BEKLE", "VERI_YOK"):
        stop = q.get("stop")
        if stop:
            uzak = f - stop
            satir.append(f"   Ne zaman çıkılır: fiyat {y(stop)} altına inerse ({q['stop_kaynak']}); "
                         f"şu an {y(uzak)} TL (%{uzak / f * 100:.1f}) üstünde.")
        if e.get("hedef"):
            satir.append(f"   Kâr al: fiyat hedefiniz {y(e['hedef'])} seviyesine gelirse.")
        ema50, eu = sv.get("ema50"), A.ema_adi(True)
        if ema50:
            if f < ema50:
                satir.append(f"   Dikkat: fiyat {eu}'nin ({y(ema50)}) altında, trend aşağı. Üstüne dönmeden ilave yapılmaz.")
            else:
                satir.append(f"   Dikkat: kapanış {eu}'nin ({y(ema50)}) altına inerse trend bozulur.")
        satir.append(f"   Kâr al sinyali: günlük CCI +{A.cci_esik()} altına dönüp kapanış düşerse (kârdaysanız kısmen sat).")
    return "\n".join(satir)


GECIKME_NOTU = "Fiyatlar Yahoo günlük verisidir (~15 dk gecikmeli); işlemden önce Fiba ekranından teyit edin. Tavsiye değildir."


def durum_metni(d):
    satir = [f"📋 DURUM ({simdi_tr():%d.%m.%Y %H:%M})"]
    if d["elde"]:
        satir.append("\n💼 ELİMDEKİLER")
        for e in sorted(d["elde"], key=lambda x: KARAR_SIRA.get(x["durum"], 9)):
            satir.append("\n" + elde_detay(e))
    if d["izlenen"]:
        satir.append("\n👁 İZLENENLER (elimde değil)")
        sira = {"AL": 0, "IZLE": 1, "ASIRI_ALIM": 2, "TREND": 3, "SAT": 4, "YOK": 5}
        for s in sorted(d["izlenen"], key=lambda x: sira.get(x["durum"], 9)):
            satir.append("\n" + izlenen_detay(s))
    if not d["elde"] and not d["izlenen"]:
        satir.append("Listede ve portföyde değerlendirilecek hisse yok. /ekle KOD ile hisse ekleyin.")
    if d["hatalar"]:
        satir.append("\n⚠️ Veri alınamayanlar: " + ", ".join(f"{k} ({s})" for k, s in d["hatalar"]))
    if d["portfoy_hata"]:
        satir.append(f"\n⚠️ Portföy: {d['portfoy_hata']}")
    if d.get("satilan_disarda"):
        satir.append(f"\nℹ️ Sattığınız ama izleme listesinde olmayan: {', '.join(d['satilan_disarda'])}. "
                     f"İzlemek için /ekle {d['satilan_disarda'][0]}")
    if d["carpan"] < 1:
        satir.append(f"\nPiyasa oynaklığı yüksek: risk ×{d['carpan']:g} uygulandı.")
    satir.append("\n" + ISIK_ACIKLAMA)
    satir.append("\n" + GECIKME_NOTU)
    return "\n".join(satir)


def portfoy_metni(d):
    if not d["elde"]:
        return "💼 Portföyde açık pozisyon yok." + (f"\n⚠️ {d['portfoy_hata']}" if d["portfoy_hata"] else "")
    satir = [f"💼 PORTFÖY ({simdi_tr():%d.%m.%Y %H:%M})"]
    top_deger = sum(e["deger"] for e in d["elde"])
    top_kz = sum(e["kz_tl"] for e in d["elde"])
    for e in sorted(d["elde"], key=lambda x: KARAR_SIRA.get(x["durum"], 9)):
        satir.append("\n" + elde_detay(e))
    satir.append(f"\nToplam güncel değer {tl(top_deger)} TL, gerçekleşmemiş K/Z {tl(top_kz)} TL.")
    if d["hatalar"]:
        satir.append("⚠️ Veri alınamayanlar: " + ", ".join(f"{k} ({s})" for k, s in d["hatalar"]))
    if d["portfoy_hata"]:
        satir.append(f"⚠️ Portföy: {d['portfoy_hata']}")
    satir.append("\n" + GECIKME_NOTU)
    return "\n".join(satir)


def ozet_metni(d, ayar, simdi=None):
    """Günlük portföy özeti (v1.8): tek mesajda toplam değer, bugünkü değişim, K/Z ve her pozisyonun kararı. Elde pozisyon yoksa None."""
    elde = d["elde"]
    if not elde:
        return None
    simdi = simdi or simdi_tr()
    kasa = float(ayar["kasa"])
    top_deger = sum(e["deger"] for e in elde)
    top_kz = sum(e["kz_tl"] for e in elde)
    maliyet = top_deger - top_kz
    gun_tl = sum(e["lot"] * (e["fiyat"] - e["onceki"]) for e in elde)
    onceki_deger = top_deger - gun_tl
    son_mum = max(e["tarih"] for e in elde)
    satir = [f"📊 GÜNLÜK PORTFÖY ÖZETİ ({simdi:%d.%m.%Y}, son mum {son_mum:%d.%m.%Y})",
             f"Toplam değer {tl(top_deger)} TL (kasanın %{top_deger / kasa * 100:.0f}'i). "
             f"Bugün {tl(gun_tl)} TL (%{gun_tl / onceki_deger * 100:+.1f}). "
             f"Gerçekleşmemiş K/Z {tl(top_kz)} TL (%{top_kz / maliyet * 100:+.1f})."]
    for e in sorted(elde, key=lambda x: KARAR_SIRA.get(x["durum"], 9)):
        q = e["q"]
        gun = (e["fiyat"] / e["onceki"] - 1) * 100
        satir.append(f"\n{e['kod']} {fiyat_yaz(e['fiyat'])} (bugün %{gun:+.1f}): {e['lot']} lot, ort. {fiyat_yaz(e['ort'])}, "
                     f"K/Z %{q['kz_yuzde']:+.1f}, ağırlık %{q['agirlik']:.0f}\n   {q['etiket']}")
        if e["durum"] not in ("CIK", "BEKLE", "VERI_YOK") and q.get("stop"):
            ek = f"; önerilen {fiyat_yaz(q['onerilen_stop'])}" if q.get("onerilen_stop") else ""
            satir.append(f"   Stop {fiyat_yaz(q['stop'])} ({q['stop_kaynak']}){ek}")
    eylem = [e["kod"] for e in elde if e["durum"] in EYLEM_KARARLARI]
    satir.append("\n" + ("Dikkat gerektiren: " + ", ".join(eylem) + " (ayrıntı için /portfoy)." if eylem
                         else "Eylem gerektiren pozisyon yok."))
    if d["hatalar"]:
        satir.append("⚠️ Veri alınamayanlar: " + ", ".join(k for k, _ in d["hatalar"][:8]))
    satir.append("\n" + GECIKME_NOTU)
    return "\n".join(satir)


def hisse_metni(kod, ayar):
    """/ASELS: tek hissenin kararı (elindeyse pozisyon kararı, değilse günlük sinyal)."""
    df, sebep = gunluk_veri(kod, taze=True)
    if df is None:
        return f"{kod}: veri alınamadı ({sebep}). Kod doğru mu?"
    acik, hedefler, _ = acik_pozisyonlar()
    carpan = risk_carpani(ayar)
    fiyat = float(df["Close"].iloc[-1])
    if kod in acik:
        v = acik[kod]
        ort = v["maliyet"] / v["lot"]
        kasa = float(ayar["kasa"])
        hd = hedefler.get(kod, {})
        q = A.pozisyon_karari(df, v["lot"], ort, fiyat, kasa, float(ayar["tek_hisse_yuzde"]),
                              kasa * float(ayar["risk_yuzde"]) / 100 * carpan, hd.get("stop"), hd.get("hedef"),
                              float(ayar["maliyet_yuzde"]) / 100, dip_durumu(kod), ayar.get("ufuk", "orta_uzun"), _endeks_df())
        deger = v["lot"] * fiyat
        e = {"kod": kod, "fiyat": fiyat, "lot": v["lot"], "ort": ort, "deger": deger,
             "kz_tl": deger * (1 - float(ayar["maliyet_yuzde"]) / 100) - v["maliyet"], "q": q,
             "sev": seviyeler(df), "hedef": hd.get("hedef"), "son_alis": son_alislar().get(kod)}
        return f"{elde_detay(e)}\n\nSon mum: {df.index[-1]:%d.%m.%Y}. {GECIKME_NOTU}"
    g = A.gunluk_sinyal(df)
    if g is None:
        return f"{kod}: sinyal hesaplanamadı (yetersiz veri)."
    s = {"kod": kod, "fiyat": fiyat, "g": g, "durum": g["tetik"], "sev": seviyeler(df),
         "satis": satis_gecmisi().get(kod)}
    if g["tetik"] == "AL":
        s["plan"] = alim_plani(df, fiyat, ayar, carpan)
    return f"{izlenen_detay(s)}\n\n{ISIK_ACIKLAMA}\nSon mum: {df.index[-1]:%d.%m.%Y}. {GECIKME_NOTU}"


def aday_tara(ayar, tg=None, chat_id=None):
    """Taramayı yapar. Döner: (sonuç sözlüğü | None, Telegram metni). /aday ve zamanlanmış tarama aynı işi kullanır.
    /aday: BIST 100 evrenini (ya da evren.txt'yi) günlük kurallarla tarar, simülasyonla süzer, en iyi birkaç adayı yazar.
    Elde tutulan hisseler de taranır (v1.6): aday çıkarlarsa 'ELİNİZDE' notu ve ekleme önerisi/uyarısı eklenir. Tarama 1-3 dk sürebilir; bu sırada bot başka komuta bakmaz."""
    try:
        import aday as ADAY
    except Exception as e:
        return None, f"aday.py yüklenemedi ({type(e).__name__}: {str(e)[:100]}). Dosya uyari.py ile aynı klasörde olmalı."
    acik, hedefler, _ = acik_pozisyonlar()
    kodlar = ADAY.evren(A.liste_yukle(EVREN_YOLU) or None)
    if tg is not None:
        tg.gonder(f"🔎 {len(kodlar)} hisse taranıyor; 1-3 dakika sürebilir, bu sırada başka komutlara cevap veremem.", chat_id)
    carpan = risk_carpani(ayar)
    kasa = float(ayar["kasa"])
    max_kayip = kasa * float(ayar["risk_yuzde"]) / 100 * carpan
    cik_kom = float(ayar["maliyet_yuzde"]) / 100

    def elde_fn(kod, df):
        """Elde tutulan hisse aday çıkarsa: pozisyon kararı (ILAVE/TUT/...) ve ilave lot; elde değilse None."""
        v = acik.get(kod)
        if not v:
            return None
        ort = v["maliyet"] / v["lot"]
        fiyat = float(df["Close"].iloc[-1])
        hd = hedefler.get(kod, {})
        q = A.pozisyon_karari(df, v["lot"], ort, fiyat, kasa, float(ayar["tek_hisse_yuzde"]), max_kayip,
                              hd.get("stop"), hd.get("hedef"), cik_kom, dip_durumu(kod), ayar.get("ufuk", "orta_uzun"), _endeks_df())
        return {"lot": v["lot"], "ort": ort, "kz_yuzde": q["kz_yuzde"], "karar": q["karar"], "etiket": q["etiket"],
                "ilave_lot": q.get("ilave_lot", 0), "aciklama": q.get("aciklama", "")}

    s = ADAY.tara(kodlar, gunluk_veri, alim_plani, dip_durumu, ayar, carpan, simdi_tr().date(), isci=4, elde_fn=elde_fn)
    simdi = simdi_tr()
    yazi = ADAY.metin(s, simdi=simdi)
    if s["son_mum"] == simdi.date() and simdi.weekday() < 5 and 10 <= simdi.hour < 18:
        yazi += ("\n\n⚠️ Seans sürüyor: bugünkü mum henüz kapanmadı, sinyaller kapanışa kadar değişebilir. "
                 "Karar için kapanıştan sonra (18:00 sonrası) tekrar /aday çalıştırın.")
    if len(s["veri_yok"]) > max(5, len(kodlar) * 0.3):
        yazi = (f"⚠️ {len(s['veri_yok'])}/{len(kodlar)} hisse için veri alınamadı (Yahoo sınırı ya da bağlantı sorunu olabilir); "
                "sonuç eksik. Birkaç dakika sonra /aday ile tekrar deneyin.\n\n") + yazi
    return s, yazi


def v3_daily_scan(ayar, tg=None, chat_id=None):
    """Strategy v3 günlük tarama: tam BIST 100 evrünü tarar, AL sinyali verenleri Telegram'a bildirir.
    portfoy.json'a YAZILMAZ (alert-first, manuel giriş onayı). Sadece sinyal önerisi gönderir.
    Döner: (sonuç_sözlüğü, telegram_metni).
    """
    try:
        import aday as ADAY
    except Exception as e:
        return None, f"aday.py yüklenemedi ({type(e).__name__}: {str(e)[:100]}). Dosya uyari.py ile aynı klasörde olmalı."

    xu100 = None
    for kod in ("XU100.IS", "XU100"):
        df_x, _ = gunluk_veri(kod, taze=True)
        if df_x is not None and not df_x.empty:
            xu100 = df_x
            break

    xU_ok_series = None
    if xu100 is not None:
        xU_ok_series = A.xu100_regime_ok(xu100)

    kodlar = A.EVREN
    carpan = risk_carpani(ayar)
    kasa = float(ayar["kasa"])
    max_kayip = kasa * float(ayar["risk_yuzde"]) / 100 * carpan
    maliyet = float(ayar["maliyet_yuzde"]) / 100

    if tg is not None:
        tg.gonder(f"🔎 v3 tarama başlıyor: {len(kodlar)} hisse (BIST 100), 1-3 dakika sürebilir.", chat_id)

    sinyaller = []
    veri_yok = []

    for i, kod in enumerate(kodlar, 1):
        df, sebep = gunluk_veri(kod, taze=True)
        if df is None:
            veri_yok.append((kod, sebep))
            continue

        xu_ok_bool = False
        if xU_ok_series is not None:
            from analiz import _align_xu100
            xu_ok_arr = _align_xu100(xU_ok_series, df.index)
            xu_ok_bool = bool(xu_ok_arr[-1]) if len(xu_ok_arr) > 0 else False

        sinyal = A.gunluk_sinyal_v3(df, xu_ok_bool)
        if sinyal is None:
            continue

        entry = sinyal["entry"]
        risk = sinyal["risk"]
        atr_val = sinyal["atr"]
        stop = sinyal["stop"]

        max_risk_tl = kasa * float(ayar["risk_yuzde"]) / 100 * carpan
        lot = int(max(0, min(max_risk_tl // (risk * (1 + maliyet)), kasa // entry)))
        if lot <= 0:
            lot = 1

        risk_tl = lot * risk
        tutar = lot * entry

        sinyaller.append({
            "kod": kod,
            "entry": entry,
            "stop": stop,
            "risk": risk,
            "atr": atr_val,
            "rsi": sinyal["rsi"],
            "rvol": sinyal["rvol"],
            "lot": lot,
            "risk_tl": round(risk_tl, 2),
            "tutar": round(tutar, 2),
        })

        if i % 10 == 0 or i == len(kodlar):
            log(f"  [{i:3d}/{len(kodlar)}] {kod}: v3 AL sinyali (cumulated {len(sinyaller)})")

    simdi = simdi_tr()
    if sinyaller:
        satirlar = [f"🟢 v3 AL ADAYLARI ({simdi:%d.%m.%Y %H:%M})",
                    f"Tarama: {len(kodlar)} hisse, {len(sinyaller)} sinyal, 0.25% komisyon göz önünde bulunduruldu.\n"]
        for s in sinyaller:
            satirlar.append(
                f"{s['kod']}: giriş≈{s['entry']:.2f} TL, stop≈{s['stop']:.2f} TL "
                f"(1.5×ATR14={s['atr']:.2f}), lot≈{s['lot']}, risk≈{s['risk_tl']:.0f} TL, "
                f"RSI={s['rsi']:.0f}, RVOL={s['rvol']:.2f}"
            )
        satirlar.append("\n⚠️ Bu bir otomatik giriş değil. Portföy eklemek için Fiba ekranından manuel işlem yapın.")
        yazi = "\n".join(satirlar)
    else:
        yazi = (f"🟡 v3 TARAMA ({simdi:%d.%m.%Y %H:%M})\n"
                f"{len(kodlar)} hisse tarandı, v3 AL sinyali yok.\n"
                f"(Filtreler: close>EMA50, EMA12>EMA50, 40≤RSI≤75, RVOL≥1.2, XU100>EMA50 2 gün)")

    if tg is not None:
        tg.gonder(yazi, chat_id)

    if veri_yok:
        yazi += "\n\n⚠️ Veri alınamayan: " + ", ".join(k for k, _ in veri_yok[:10])
        if len(veri_yok) > 10:
            yazi += f" ... (+{len(veri_yok) - 10})"

    return {"sinyaller": sinyaller, "veri_yok": veri_yok, "toplam_tarama": len(kodlar)}, yazi


def v3_pozisyon_kontrol(ayar, tg=None, chat_id=None):
    """Mevcut portföydeki v3 pozisyonlarını izler, çıkış koşulları gerçekleşirse Telegram'a bildirir.
    portfoy.json'u günceller (kısmi çıkış, stop hareketi, zaman durumu vb.).
    Döner: (güncellenen_portfoy_sözlüğü, bildirim_metni).
    """
    try:
        pf = A.portfoy_yukle(PORTFOY_YOLU)
    except Exception as e:
        return None, f"portfoy.json okunamadı ({e})"

    islemler = pf.get("islemler", [])
    hedefler = pf.get("hedefler", {})
    acik, _, _ = acik_pozisyonlar()

    bildirimler_listesi = []
    portfoy_degisti = False

    for kod in list(acik.keys()):
        v = acik[kod]
        v3_islem = None
        for t in islemler:
            if t.get("kod") == kod and t.get("yon") == "AL" and t.get("strategy") == "v3":
                v3_islem = t
                break
        if v3_islem is None:
            continue

        df, sebep = gunluk_veri(kod, taze=True)
        if df is None:
            continue

        entry = v3_islem["entry"]
        risk = v3_islem["risk"]
        stop = v3_islem["stop"]
        lot = v["lot"]
        partial_exited = v3_islem.get("partial_exited", False)
        reached_1r = v3_islem.get("reached_1r", False)
        days_held = v3_islem.get("days_held", 0) + 1
        fiyat = float(df["Close"].iloc[-1])
        o_gun = float(df["Open"].iloc[-1])
        h_gun = float(df["High"].iloc[-1])
        l_gun = float(df["Low"].iloc[-1])
        c_gun = fiyat

        close_s = df["Close"].astype(float)
        ema25 = float(A._ema(close_s, 25).iloc[-1])

        hedef_1r = entry + 1.0 * risk
        hedef_2r = entry + 2.0 * risk
        kismi_lot = lot // 2 if lot // 2 > 0 else 1

        exit_price = None
        exit_reason = None

        if not partial_exited and o_gun < stop:
            exit_price = o_gun
            exit_reason = "gap_stop"
        elif not partial_exited and l_gun <= stop:
            exit_price = stop
            exit_reason = "stop"
        elif not partial_exited and h_gun >= hedef_2r:
            exit_price = hedef_2r
            exit_reason = "kismi_2R"
        elif partial_exited and c_gun < ema25:
            exit_price = c_gun
            exit_reason = "ema25_trail"
        elif days_held >= 20 and not reached_1r and not partial_exited:
            exit_price = c_gun
            exit_reason = "time_stop"

        if not reached_1r and h_gun >= hedef_1r:
            reached_1r = True
            v3_islem["reached_1r"] = True
            portfoy_degisti = True

        if exit_price is not None:
            r_son = (exit_price - entry) / risk if risk > 0 else 0.0

            if exit_reason == "kismi_2R":
                bildirimler_listesi.append(
                    f"🔔 v3 +2R KISMI ÇIKIŞ: {kod} %{kismi_lot/lot*100:.0f} satış @ {exit_price:.2f} TL "
                    f"(R={r_son:+.2f}), kalan stop → maliyet ({entry:.2f})"
                )
                v3_islem["partial_exited"] = True
                v3_islem["breakeven_stop"] = entry
                kalan_lot = lot - kismi_lot
                for t in islemler:
                    if t.get("kod") == kod and t.get("yon") == "AL" and t.get("strategy") == "v3":
                        t["kalan_lot"] = kalan_lot
                        t["partial_exited"] = True
                        t["breakeven_stop"] = entry
                        break
                if kod in hedefler:
                    hedefler[kod]["stop"] = entry
                    hedefler[kod]["v3_state"] = "trailing_ema25"
                portfoy_degisti = True
                continue

            elif exit_reason in ("stop", "gap_stop", "ema25_trail", "time_stop"):
                kalan_lot = v3_islem.get("kalan_lot", lot)
                bildirimler_listesi.append(
                    f"🔴 v3 ÇIKIŞ ({exit_reason}): {kod} {kalan_lot} lot @ {exit_price:.2f} TL "
                    f"(R={r_son:+.2f})"
                )
                yenı_id = max([t.get("id", 0) for t in islemler]) + 1 if islemler else 1
                islemler.append({
                    "id": yenı_id,
                    "tarih": simdi_tr().strftime("%Y-%m-%d"),
                    "kod": kod,
                    "yon": "SAT",
                    "lot": kalan_lot,
                    "fiyat": round(exit_price, 2),
                    "komisyon": maliyet,
                    "strategy": "v3",
                    "exit_reason": exit_reason,
                })
                if kod in hedefler:
                    hedefler[kod]["v3_state"] = "closed"
                    hedefler[kod]["stop"] = None
                portfoy_degisti = True
                continue

        v3_islem["days_held"] = days_held
        portfoy_degisti = True

    if portfoy_degisti:
        A.portfoy_kaydet(PORTFOY_YOLU, pf)

    yazi = ""
    if bildirimler_listesi:
        simdi = simdi_tr()
        yazi = f"📋 v3 POZİSYON KONTROL ({simdi:%d.%m.%Y %H:%M})\n" + "\n".join(bildirimler_listesi)
        if tg is not None:
            tg.gonder(yazi, chat_id)

    return pf, yazi


def aday_metni(ayar, tg=None, chat_id=None):
    """ /aday komutu ve --aday: yalnızca metni döner."""
    return aday_tara(ayar, tg, chat_id)[1]


YARDIM = """🤖 BIST uyarı botu komutları
/durum : listedeki ve portföydeki tüm hisselerin güncel kararı
/portfoy : elinizdeki pozisyonlar, K/Z ve kararlar
/ASELS (veya /hisse ASELS) : tek hissenin kararı
/ozet : portföyün günlük özeti (tek mesaj). Hafta içi her gün kapanıştan sonra (varsayılan 18:45) kendiliğinden de gelir
/liste : izleme listesi
/aday : BIST 100'ü tarayıp günün adaylarını sıralar (1-3 dk sürer). Hafta içi her gün kapanıştan sonra (varsayılan 18:30) kendiliğinden de gelir
/v3tarama : Strateji v3 ile BIST 100'ü tarar ve AL adaylarını Telegram'a gönderir (portfoy.json'a yazılmaz)
/ekle KOD [KOD ...] : listeye ekle (örn. /ekle KCHOL SISE)
/cikar KOD : listeden çıkar
/yardim : bu mesaj

Alım/satım kaydı ve stop/hedef girişi uygulamadaki Portföy sekmesinden yapılır.
Uyarılar günlük kapanış kurallarına dayanır, tavsiye değildir."""


# ------------------------------------------------------------------ komutlar
def komut_isle(metin, tg, chat_id, ayar):
    """Gelen metne cevap verir. Cevap metnini döner (gönderen çağıran)."""
    parcalar = metin.strip().split()
    if not parcalar:
        return None
    ilk = parcalar[0].lstrip("/").split("@")[0]
    arg = parcalar[1:]
    komut = ilk.lower()
    if komut in ("start", "yardim", "yardım", "help"):
        return YARDIM
    if komut == "durum":
        return durum_metni(degerlendir(ayar))
    if komut in ("portfoy", "portföy"):
        return portfoy_metni(degerlendir(ayar))
    if komut in ("ozet", "özet"):
        return ozet_metni(degerlendir(ayar), ayar) or "💼 Portföyde açık pozisyon yok."
    if komut == "liste":
        liste = A.liste_yukle(HISSELER_YOLU) or []
        acik, _, _ = acik_pozisyonlar()
        ek = [k for k in acik if k not in liste]
        yazi = f"📃 İzleme listesi ({len(liste)}): " + (", ".join(liste) if liste else "boş")
        if ek:
            yazi += f"\nPortföyde olduğu için ayrıca izlenenler: {', '.join(ek)}"
        return yazi
    if komut == "aday":
        return aday_metni(ayar, tg, chat_id)
    if komut == "v3tarama":
        s, yazi = v3_daily_scan(ayar, tg, chat_id)
        return yazi
    if komut == "ekle":
        if not arg:
            return "Kullanım: /ekle KOD [KOD ...]  (örn. /ekle KCHOL SISE)"
        liste = A.liste_yukle(HISSELER_YOLU) or []
        eklendi, atlandi = [], []
        for ham in arg:
            kod = A.kod_temizle(ham)
            if not kod:
                atlandi.append(f"{ham} (geçersiz kod)")
            elif kod in liste:
                atlandi.append(f"{kod} (zaten listede)")
            else:
                df, sebep = gunluk_veri(kod, taze=True)
                if df is None:
                    atlandi.append(f"{kod} (Yahoo'da veri yok: {sebep})")
                else:
                    liste.append(kod)
                    eklendi.append(kod)
        if eklendi:
            A.liste_kaydet(HISSELER_YOLU, liste)
        yazi = ("✅ Eklendi: " + ", ".join(eklendi)) if eklendi else "Hiçbir hisse eklenmedi."
        if atlandi:
            yazi += "\n⚠️ Atlandı: " + ", ".join(atlandi)
        return yazi + f"\nListe {len(liste)} hisse. İlk değerlendirme bir sonraki kontrolde ya da /durum ile."
    if komut in ("cikar", "çıkar", "sil"):
        if not arg:
            return "Kullanım: /cikar KOD"
        kod = A.kod_temizle(arg[0])
        liste = A.liste_yukle(HISSELER_YOLU) or []
        if not kod or kod not in liste:
            return f"{arg[0].upper()} listede yok. /liste ile bakın."
        liste.remove(kod)
        A.liste_kaydet(HISSELER_YOLU, liste)
        acik, _, _ = acik_pozisyonlar()
        ek = f"\nNot: {kod} portföyünüzde açık pozisyon olduğu için izlenmeye devam eder." if kod in acik else ""
        return f"🗑️ {kod} listeden çıkarıldı. Liste {len(liste)} hisse.{ek}"
    if komut == "hisse" and arg:
        kod = A.kod_temizle(arg[0])
        return hisse_metni(kod, ayar) if kod else f"{arg[0]} geçerli bir hisse kodu değil."
    kod = A.kod_temizle(ilk)                     # /ASELS veya düz "ASELS"
    if kod and 3 <= len(kod) <= 6:
        return hisse_metni(kod, ayar)
    return "Anlaşılmadı. Komutlar için /yardim yazın."


# ------------------------------------------------------------------ zamanlı kontrol ve bildirim
def gecmis_yaz(kod, tur, durum, fiyat, metin):
    try:
        yeni = not os.path.exists(GECMIS_YOLU)
        with open(GECMIS_YOLU, "a", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            if yeni:
                w.writerow(["Zaman", "Hisse", "Tür", "Durum", "Fiyat", "Mesaj"])
            w.writerow([f"{simdi_tr():%Y-%m-%d %H:%M}", kod, tur, durum, round(fiyat, 2), metin.replace("\n", " | ")[:300]])
    except Exception as e:
        log("Geçmiş dosyası yazılamadı:", e)


def bildirimler(d, onceki, bugun):
    """Önceki bildirilen duruma göre gönderilecek mesajlar. Döner: [(anahtar, yeni_durum_kaydı, metin, kod, durum, fiyat)].
    Kurallar: elde tutulan hissede karar değiştiyse (ilk görülen TUT hariç) bildir; izlenen hissede yalnızca AL'a geçince bildir.
    Aynı durum aynı gün tekrar bildirilmez."""
    giden = []
    for e in d["elde"]:
        anahtar, yeni = e["kod"], f"P:{e['durum']}"
        eski = (onceki.get(anahtar) or {}).get("durum")
        if eski and not eski.startswith("P:"):
            eski = None                                   # izlenenden portföye geçti: karşılaştırma yeniden başlar
        if eski == yeni or (eski is None and e["durum"] == "TUT") or e["durum"] == "VERI_YOK":
            if eski != yeni:
                onceki[anahtar] = {"durum": yeni, "tarih": str(bugun)}   # sessiz kayıt
            continue
        simge = "↪️ Karar değişti" if eski else "💼 Pozisyon"
        onc = f" (önceki: {eski[2:]})" if eski else ""
        giden.append((anahtar, {"durum": yeni, "tarih": str(bugun)},
                      f"{simge}{onc}\n{elde_detay(e)}", e["kod"], e["durum"], e["fiyat"]))
    for s in d["izlenen"]:
        anahtar, yeni = s["kod"], f"A:{s['durum']}"
        eski = (onceki.get(anahtar) or {}).get("durum")
        if eski and not eski.startswith("A:"):
            eski = None                                   # portföyden çıktı (satıldı): yeniden başlar
        if eski == yeni:
            continue
        if s["durum"] == "AL":
            giden.append((anahtar, {"durum": yeni, "tarih": str(bugun)}, f"🟢 YENİ AL SİNYALİ\n{izlenen_detay(s)}",
                          s["kod"], "AL", s["fiyat"]))
        else:
            onceki[anahtar] = {"durum": yeni, "tarih": str(bugun)}      # sessiz kayıt (AL'dan çıkınca da sessiz)
    return giden + stop_bildirimleri(d, onceki, bugun)


STOP_ESIK = 0.01                   # öneri, mevcut/önceki stop'tan fiyatın en az %1'i kadar yüksekse bildir


def stop_bildirimleri(d, onceki, bugun):
    """İz süren stop (v1.8): elde tutulan hissede önerilen stop, geçerli stop'un (ya da daha önce bildirilen önerinin)
    üstüne fiyatın %1'inden fazla çıkarsa 'stop'u yukarı çekin' bildirimi. ÇIK/BEKLE/VERİ YOK kararlarında gönderilmez.
    Durum anahtarı 'stop:KOD' (karar bildiriminden ayrı). Döner: bildirimler listesi (bildirimler() ile aynı biçim)."""
    giden = []
    for e in d["elde"]:
        q = e["q"]
        oneri = q.get("onerilen_stop")
        if e["durum"] in ("CIK", "BEKLE", "VERI_YOK") or not oneri:
            continue
        anahtar, y = "stop:" + e["kod"], fiyat_yaz
        stop = q.get("stop") or 0.0
        ref = stop
        k = onceki.get(anahtar)
        if k and k.get("ort") and abs(k["ort"] / e["ort"] - 1) < 0.005:     # aynı pozisyon: önceki öneriyi geçmeli
            ref = max(ref, float(k.get("oneri", 0)))
        if oneri < ref + STOP_ESIK * e["fiyat"]:
            continue
        neden = (f"kâr %5'i aştı: stop'u maliyete ({y(e['ort'])}) çekmek kaybı sıfırlar"
                 if abs(oneri - e["ort"]) < 0.01 else "önceki 5 günün dibi yükseldi: stop'u yukarı taşımak kârı korur")
        metin = (f"📈 İZ SÜREN STOP: {e['kod']}\n   Stop'u {y(oneri)} seviyesine çekmeyi düşünün "
                 f"(şu an {y(stop)}, {q.get('stop_kaynak') or 'stop'}).\n"
                 f"   Fiyat {y(e['fiyat'])}, ort. maliyet {y(e['ort'])}, K/Z %{q['kz_yuzde']:+.1f}. Neden: {neden}.\n"
                 f"   Fiba'da stop emrini siz güncellersiniz; bot yeni stop'a göre karar versin diye uygulamada Portföy → "
                 f"stop alanını da güncelleyin.")
        giden.append((anahtar, {"oneri": oneri, "ort": e["ort"], "tarih": str(bugun)}, metin, e["kod"], "STOP_YUKARI", e["fiyat"]))
    return giden


def _portfolio_action_alerts(tg, d, durum, bugun, chat_id=None):
    """Elde tutulan pozisyonlar için SAT / STOP / İLAVE / HEDEF eylem uyarıları."""
    gonderilen = 0
    for e in d["elde"]:
        kod = e["kod"]
        q = e["q"]
        karar = q.get("karar", "")
        fiyat = e["fiyat"]
        # STOP / HEDEF kontrolü: fiyat stop veya hedef seviyesine ulaştıysa
        hd = e.get("hedef")
        stop = q.get("stop")
        tetik_tur = None
        etiket = None
        if stop is not None and fiyat <= stop:
            tetik_tur = "STOP"
            etiket = "🔴 STOP TETİKLEDİ"
        elif hd is not None and fiyat >= hd:
            tetik_tur = "HEDEF"
            etiket = "✅ HEDEF İLE BÜYÜLDÜ"
        elif karar in ("ILAVE", "AZALT", "KAR_AL", "CIK"):
            tetik_tur = karar
            etiket_map = {"ILAVE": "➕ İLAVE FIRSATI", "AZALT": "➖ AZALTIM SİNYALİ",
                          "KAR_AL": "💰 KAR AL SİNYALİ", "CIK": "🔴 ÇIKIŞ SİNYALİ"}
            etiket = etiket_map.get(karar, f"⚠️ {karar}")
        if tetik_tur is None or etiket is None:
            continue
        # Portfolio eylemleri için prvol gerekli değil (çıkış sinyalleri)
        rvol_val = None
        rsi_val = q.get("rsi", 0) if isinstance(q, dict) else 0
        cci_val = q.get("cci", 0) if isinstance(q, dict) else 0
        pb_val = q.get("pctb", 0) if isinstance(q, dict) else 0
        stop_val = q.get("stop") or stop
        hedef_val = hd or e.get("hedef")
        ok = aksiyon_alarmı(
            tg, kod, fiyat, rvol_val, rsi_val, cci_val, pb_val,
            stop_val, hedef_val, etiket, tetik_tur, chat_id=chat_id, bugun=bugun)
        if ok:
            gonderilen += 1
            time.sleep(1.1)
    return gonderilen


def _breakout_alerts(tg, d, durum, bugun, chat_id=None):
    """İzleme listenindeki hisseler için 3-tier kırılım / trend sinyal uyarıları."""
    gonderilen = 0
    for s in d["izlenen"]:
        kod = s["kod"]
        df, sebep = gunluk_veri(kod, taze=True)
        if df is None:
            continue
        prvol = projected_rvol(df, simdi_tr())
        sonuc = sinyal_3_katmani(df, kod, prvol)
        if sonuc is None:
            continue
        tier, sig = sonuc
        if tier == "OVERBOUGHT":
            continue  # Aşırı alım uyarısı gönderilmez
        if tier in ("TIER1", "TIER2", "TIER3"):
            ok = aksiyon_alarmı(
                tg, kod, sig["fiyat"], sig["rvol"], sig["rsi"], sig["cci"], sig["pb"],
                sig["stop"], sig["hedef"], sig["etiket"], tier, chat_id=chat_id, bugun=bugun)
            if ok:
                gonderilen += 1
                time.sleep(1.1)
    return gonderilen


def kontrol_turu(tg, ayar, durum, etiket, bayat_atla=True):
    """Bir kontrol turu. Sadece eylem gerektiren bildirimleri gönderir; boş/sabit mesaj gönderilmez."""
    log(f"Kontrol başladı ({etiket}).")
    d = degerlendir(ayar, tazele=True)
    bugun = simdi_tr().date()
    toplam = len(d["elde"]) + len(d["izlenen"]) + len(d["hatalar"])
    hepsi_hatali = bool(toplam) and len(d["hatalar"]) == toplam
    # Veri hatalarını YALNIZCA konsola yaz, Telegram'a gönderme (silent mod)
    if toplam and len(d["hatalar"]) >= max(1, toplam / 2):
        anahtar = f"veri_hata_{bugun}_{etiket}"
        if anahtar not in durum["bildirilen_hatalar"]:
            log(f"⚠️ Veri alınamadı: {len(d['hatalar'])}/{toplam} hisse için Yahoo verisi gelmedi "
                f"({', '.join(k for k, _ in d['hatalar'][:6])}...).")
            durum["bildirilen_hatalar"].append(anahtar)
    # Bugüne ait olmayan mumları filtrele
    if bayat_atla:
        taze_elde = [e for e in d["elde"] if e["tarih"] == bugun]
        taze_izl = [s for s in d["izlenen"] if s["tarih"] == bugun]
        bayat = len(d["elde"]) + len(d["izlenen"]) - len(taze_elde) - len(taze_izl)
        if bayat:
            log(f"{bayat} hissede son mum bugüne ait değil (tatil/gecikme olabilir): atlandı.")
        d["elde"], d["izlenen"] = taze_elde, taze_izl
    gun_ici = etiket != "kapanış"
    gonderilen = 0
    # Mevcut durum-değişikliği bildirimlerini (SAT, AL vb.) filtrele: sadece eylem gerektirenleri gönder
    for anahtar, kayit, metin, kod, dur, fiyat in bildirimler(d, durum["son"], bugun):
        if dur not in ("SAT", "STOP_YUKARI", "ILAVE", "HEDEF"):
            continue  # Rutin/değişmeyen bildirimleri atla (silent mod)
        tam = metin + ("\n\n(Gün içi kontrol: seans kapanışına kadar değişebilir.)" if gun_ici else "") + "\n" + GECIKME_NOTU
        if tg.gonder(tam):
            durum["son"][anahtar] = kayit
            gecmis_yaz(kod, "bildirim", dur, fiyat, metin)
            gonderilen += 1
            if "--once" in sys.argv:
                print("GITHUB_ACTIONS_ONCE_DONE")
                break
            time.sleep(1.1)
    # Portfolio eylem uyarıları (STOP, HEDEF, İLAVE vb.)
    gonderilen += _portfolio_action_alerts(tg, d, durum, bugun)
    # 3-tier kırılım / trend sinyal uyarıları (watchlist)
    gonderilen += _breakout_alerts(tg, d, durum, bugun)
    durum["bildirilen_hatalar"] = durum["bildirilen_hatalar"][-30:]
    json_yaz(DURUM_YOLU, durum)
    log(f"Kontrol bitti: {gonderilen} eylem bildirimi gönderildi.")

    # --- Strategy v3 pozisyon izleme ---
    try:
        pf_v3, yazi_v3 = v3_pozisyon_kontrol(ayar, tg, chat_id)
        if yazi_v3:
            log(f"v3 pozisyon kontrolü: {yazi_v3[:80]}...")
    except Exception as e_:
        log(f"v3 pozisyon kontrolü hatası: {tg._temizle(e_)}")

    return -1 if hepsi_hatali else gonderilen


def durum_yukle():
    v = json_oku(DURUM_YOLU, {})
    v.setdefault("son", {})
    v.setdefault("yapilan", {})
    v.setdefault("update_id", None)
    v.setdefault("bildirilen_hatalar", [])
    v.setdefault("aday_son", None)
    v.setdefault("aday_deneme", {})
    v.setdefault("ozet_son", None)
    v.setdefault("ozet_deneme", {})
    return v


def kontrol_saatleri(ayar):
    saatler = []
    for s in ayar.get("kontrol_saatleri", []):
        try:
            h, m = (int(x) for x in str(s).split(":"))
            if 0 <= h < 24 and 0 <= m < 60:
                saatler.append((h, m, s))
        except Exception:
            log(f"Geçersiz kontrol saati atlandı: {s}")
    return sorted(saatler)


_yeniden = {}


def zamanlanmis_kontrol(tg, ayar, durum):
    """Hafta içi, saati geçmiş ve bugün yapılmamış kontrol varsa EN SONUNCUSUNU çalıştırır (kaçırılanlar birikmez)."""
    simdi = simdi_tr()
    if simdi.weekday() >= 5:
        return
    bugun = str(simdi.date())
    yapilan = durum["yapilan"].setdefault(bugun, [])
    for k in list(durum["yapilan"]):                      # eski günleri temizle
        if k != bugun:
            durum["yapilan"].pop(k)
    saatler = kontrol_saatleri(ayar)
    gelmis = [(h, m, s) for h, m, s in saatler if (simdi.hour, simdi.minute) >= (h, m)]
    bekleyen = [x for x in gelmis if x[2] not in yapilan]
    if not bekleyen:
        return
    h, m, s = bekleyen[-1]
    for _, _, atlanan in bekleyen:
        yapilan.append(atlanan)
    # Gün içi kontrol mü, kapanış kontrolü mü: 18:00'dan sonrakiler kapanış
    etiket = "kapanış" if (h, m) >= (18, 0) else f"gün içi {s}"
    sonuc = kontrol_turu(tg, ayar, durum, etiket)
    if sonuc == -1:                                       # hiçbir hisse için veri gelmedi (bağlantı yok olabilir)
        deneme = _yeniden.get((bugun, s), 0) + 1
        _yeniden[(bugun, s)] = deneme
        if deneme < 3:
            log(f"Hiç veri gelmedi; yeniden denenecek ({deneme}/3).")
            for _, _, atlanan in bekleyen:
                yapilan.remove(atlanan)


ADAY_SAATI = "18:30"               # varsayılan; uyari_ayar.json → "aday_saati" ile değişir, "kapali" yazılırsa otomatik tarama durur
ADAY_DENEME = 3                    # veri gelmezse/gönderim olmazsa günde en çok bu kadar deneme
ADAY_ARA = 300                     # sn: iki deneme arası
_aday_son_deneme = {"t": 0.0}


def _gunluk_saat(ayar, anahtar, varsayilan):
    """Günlük otomatik iş saati (saat, dakika) ya da None (kapalı). Geçersiz değerde varsayılan."""
    ham = ayar.get(anahtar, varsayilan)
    if ham in (None, False, "") or str(ham).strip().lower() in ("kapali", "kapalı", "yok", "off"):
        return None
    try:
        h, m = (int(x) for x in str(ham).split(":"))
        if 0 <= h < 24 and 0 <= m < 60:
            return h, m
    except Exception:
        pass
    log(f"Geçersiz {anahtar} ({ham}); varsayılan {varsayilan} kullanılıyor.")
    h, m = varsayilan.split(":")
    return int(h), int(m)


def aday_saati(ayar):
    return _gunluk_saat(ayar, "aday_saati", ADAY_SAATI)


OZET_SAATI = "18:45"
_ozet_son_deneme = {"t": 0.0}


def ozet_saati(ayar):
    return _gunluk_saat(ayar, "ozet_saati", OZET_SAATI)


def _rapor_gonder(tg, ayar):
    """--once için eylem odaklı portföy durumu raporu. Sadece eylem gerektiren
    pozisyon (SAT/STOP/İLAVE/HEDEF) veya kırılım sinyali varsa gönderir;
    boşsa konsola yazar, Telegram'a göndermez (silent mod)."""
    d = degerlendir(ayar, tazele=True)
    if d is None:
        log("Portföy raporu: veri yok, sessiz.")
        return
    # Sadece eylem gerektiren pozisyonları gönder
    eylem_elde = [e for e in d.get("elde", []) if e.get("durum") in ("SAT", "STOP_YUKARI", "ILAVE", "HEDEF",
                                                                      "CIK", "KAR_AL", "AZALT")]
    if not eylem_elde:
        log("Portföy raporu: eylem gerektiren pozisyon yok, sessiz.")
        return
    satir = ["📊 PORTFÖY EYLEM RAPORU\n"]
    for e in sorted(eylem_elde, key=lambda x: KARAR_SIRA.get(x["durum"], 9)):
        satir.append("\n" + elde_detay(e))
    msg = "\n".join(satir) + "\n" + GECIKME_NOTU
    tg.gonder(msg)


def zamanlanmis_ozet(tg, ayar, durum):
    """Hafta içi, özet saati geçmişse ve bugün gönderilmediyse günlük portföy özetini yollar (günde bir kez, aday taramasıyla
    aynı deneme kuralları). Açık pozisyon yoksa ya da son mum bugüne ait değilse (tatil) sessiz kalır."""
    simdi = simdi_tr()
    if simdi.weekday() >= 5:
        return
    saat = ozet_saati(ayar)
    if saat is None or (simdi.hour, simdi.minute) < saat:
        return
    bugun = str(simdi.date())
    if durum.get("ozet_son") == bugun:
        return
    deneme = durum.get("ozet_deneme") or {}
    n = deneme.get("n", 0) if deneme.get("tarih") == bugun else 0
    if n >= ADAY_DENEME or time.time() - _ozet_son_deneme["t"] < ADAY_ARA:
        return
    _ozet_son_deneme["t"] = time.time()
    n += 1
    durum["ozet_deneme"] = {"tarih": bugun, "n": n}
    json_yaz(DURUM_YOLU, durum)
    if not acik_pozisyonlar()[0]:
        log("Açık pozisyon yok: günlük özet gönderilmedi.")
        durum["ozet_son"] = bugun
        json_yaz(DURUM_YOLU, durum)
        return
    log(f"Günlük özet hazırlanıyor (deneme {n}/{ADAY_DENEME}).")
    try:
        d = degerlendir(ayar, tazele=True)
    except Exception as e:
        log("Özet hatası:", tg._temizle(e))
        d = None
    if d is not None and d["elde"]:
        taze = [e for e in d["elde"] if e["tarih"] == simdi.date()]
        if not taze:
            log("Son mum bugüne ait değil (tatil/gecikme olabilir): günlük özet gönderilmedi.")
            durum["ozet_son"] = bugun
            json_yaz(DURUM_YOLU, durum)
            return
        d["elde"] = taze
        yazi = ozet_metni(d, ayar, simdi)
        if tg.gonder(yazi):
            durum["ozet_son"] = bugun
            gecmis_yaz("-", "ozet", "gunluk", 0, f"{len(taze)} pozisyon")
            log("Günlük özet gönderildi.")
        else:
            log("Özet gönderilemedi; yeniden denenecek.")
    elif n >= ADAY_DENEME:
        tg.gonder(f"⚠️ Günlük portföy özeti {ADAY_DENEME} denemede de hazırlanamadı (veri alınamadı). /ozet ile elle deneyin.")
    else:
        log(f"Özet için veri gelmedi; {ADAY_ARA // 60} dk sonra yeniden denenecek.")
    json_yaz(DURUM_YOLU, durum)


def zamanlanmis_aday(tg, ayar, durum):
    """Hafta içi, aday saati geçmişse ve bugün gönderilmediyse BIST 100 taramasını yapıp Telegram'a yollar (günde bir kez).
    Program geç açılırsa (aynı gün içinde) hemen çalışır. Son mum bugüne ait değilse (tatil) sessiz kalır."""
    simdi = simdi_tr()
    if simdi.weekday() >= 5:
        return
    saat = aday_saati(ayar)
    if saat is None or (simdi.hour, simdi.minute) < saat:
        return
    bugun = str(simdi.date())
    if durum.get("aday_son") == bugun:
        return
    deneme = durum.get("aday_deneme") or {}
    n = deneme.get("n", 0) if deneme.get("tarih") == bugun else 0
    if n >= ADAY_DENEME or time.time() - _aday_son_deneme["t"] < ADAY_ARA:
        return
    _aday_son_deneme["t"] = time.time()
    n += 1
    durum["aday_deneme"] = {"tarih": bugun, "n": n}
    json_yaz(DURUM_YOLU, durum)                            # çökse bile deneme sayısı kaybolmasın
    log(f"Otomatik aday taraması başladı (deneme {n}/{ADAY_DENEME}).")
    try:
        s, yazi = aday_tara(ayar)
    except Exception as e:
        log("Aday taraması hatası:", tg._temizle(e))
        s = None
    if s is not None and s["taranan"] and s["son_mum"] != simdi.date():
        log(f"Son mum {s['son_mum']}: bugüne ait değil (tatil/gecikme olabilir); bugün aday mesajı gönderilmedi.")
        durum["aday_son"] = bugun
        json_yaz(DURUM_YOLU, durum)
        return
    if s is None or not s["taranan"]:
        if n >= ADAY_DENEME:
            tg.gonder(f"⚠️ Günlük aday taraması {ADAY_DENEME} denemede de yapılamadı (veri alınamadı ya da hata). "
                      f"Bağlantıyı kontrol edip /aday yazarak elle deneyin.")
        else:
            log(f"Aday taraması sonuç vermedi; {ADAY_ARA // 60} dk sonra yeniden denenecek.")
        return
    tam = "🕕 GÜNLÜK KAPANIŞ TARAMASI (otomatik)\n" + yazi
    if tg.gonder(tam):
        durum["aday_son"] = bugun
        for a in s["adaylar"][:5]:
            gecmis_yaz(a["kod"], "aday", a["isik"], a["fiyat"],
                       f"{_emojisiz(a['g']['etiket'])}; beklenen R {a['sim']['beklenen_r']:+.2f}; stop {fiyat_yaz(a['plan']['stop'])}")
        if not s["adaylar"]:
            gecmis_yaz("-", "aday", "aday yok", 0, f"{s['taranan']} hisse tarandı, {s['al']} AL sinyali, aday yok")
        log(f"Aday taraması gönderildi ({len(s['adaylar'])} aday).")
    else:
        log("Aday mesajı gönderilemedi; yeniden denenecek.")
    json_yaz(DURUM_YOLU, durum)


ORB_ARA = 300                      # sn: gün içi kontrol aralığı
_orb_son = [0.0]


def orb_veri(kod):
    """Yahoo 5 dk mumlar (1 ay). Hata/boş: None."""
    try:
        if A.emtia_mi(kod):
            return None                                   # ORB yalnızca BIST seansı için
        df = A.yahoo_gecmis(kod, "1mo", "5m")
        return None if df is None or df.empty else df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    except Exception:
        return None


def orb_plan(df5, dg, ayar, carpan, elde_deger=0.0, son_giris="14:00", min_rvol=1.2, hedef_r=1.5):
    """Uygulamadaki ORB kurallarının aynısı (stop = OR orta noktası, hedef 1.5R; kritik koşullar: kırılım, VWAP üstü,
    kovalama <= 0.5R, saat <= son_giris, günlük SAT yok, RVOL >= min). Son TAMAMLANMIŞ 5 dk mumu kullanır.
    Döner: {giris, stop, hedef, lot, or_high, or_low, saat, anlik, kosul, eksik} ya da None (bugüne ait OR yok)."""
    s = A.seans_filtrele(df5)
    o = A.bugun_or(df5)
    if s.empty or not o or o["tarih"] != simdi_tr().date():
        return None
    if (pd.Timestamp.now(tz=s.index[-1].tz) - s.index[-1]).total_seconds() < 300:
        s = s.iloc[:-1]                                   # son mum henüz kapanmadı
    if len(s) <= A.OR_BAR or s.index[-1].date() != o["tarih"]:
        return None
    d5 = df5.loc[:s.index[-1]]
    anlik = float(s["Close"].iloc[-1])
    hi, lo = o["tavan"], o["taban"]
    stop = A.tikle((hi + lo) / 2, "asagi")
    giris = round(anlik, 2)
    risk = round(giris - stop, 2)
    hedef = A.tikle(giris + hedef_r * risk, "asagi")
    kasa = float(ayar["kasa"])
    max_kayip = kasa * float(ayar["risk_yuzde"]) / 100 * carpan
    kom = float(ayar["maliyet_yuzde"]) / 100
    lot = 0
    if risk > 0:
        limit = kasa * float(ayar["tek_hisse_yuzde"]) / 100
        lot = int(max(0, min(max_kayip // (risk + kom * (giris + stop)), kasa // giris, (limit - elde_deger) // giris)))
    vw, rv = A.vwap(A.seans_filtrele(d5)).iloc[-1], A.rvol(d5)
    gun = A.gunluk_sinyal(dg)
    saat = s.index[-1].strftime("%H:%M")
    kos = [("kırılım yok (fiyat OR tavanı altında)", anlik > hi),
           ("fiyat VWAP altında", bool(pd.notna(vw) and anlik > vw)),
           ("kovalama (giriş tetikten 0.5R'den uzak)", bool(hi - stop > 0 and (giris - hi) / (hi - stop) <= 0.5)),
           (f"saat {son_giris}'den sonra", saat <= son_giris),
           ("günlük SAT/trend bozulması var", not (gun and gun["tetik"] == "SAT")),
           ((f"hacim zayıf (RVOL {rv:.2f} < {min_rvol:g})" if rv is not None else "RVOL hesaplanamadı"),
            bool(rv is not None and rv >= min_rvol)),
           ("risk/ağırlık sınırına göre lot çıkmıyor", risk > 0 and lot > 0)]
    return {"giris": giris, "stop": stop, "hedef": hedef, "lot": lot, "or_high": hi, "or_low": lo, "saat": saat,
            "anlik": anlik, "kosul": all(k for _, k in kos), "eksik": [a for a, k in kos if not k]}


def gun_ici_uyarilar(tg, ayar, durum):
    """v1.12: hafta içi 10:20-17:50, 5 dk'da bir, YALNIZCA elde tutulan hisseler için (günde en çok bir kez/tür/hisse):
    (1) EMA50 altı: canlı fiyat bugün günlük EMA50'nin altına indi (günlük kapanış beklenmez);
    (2) ORB GİRİŞ: uygulamadaki tüm kritik ORB koşulları sağlandı (ilave için; lot, elde tutulan değeri düşer);
    (3) ORB STOP: ORB girişi bildirilmişse fiyat (son 5 dk kapanışı) ORB stop'una (OR orta noktası) indi."""
    simdi = simdi_tr()
    if simdi.weekday() >= 5 or not ((10, 20) <= (simdi.hour, simdi.minute) <= (17, 50)):
        return
    if time.time() - _orb_son[0] < ORB_ARA:
        return
    _orb_son[0] = time.time()
    acik, hedefler, _ = acik_pozisyonlar()
    if not acik:
        return
    bugun = str(simdi.date())
    kayit = durum.setdefault("orb", {})
    for k in [k for k in kayit if not k.startswith(bugun)]:
        kayit.pop(k)
    carpan = risk_carpani(ayar)
    y = fiyat_yaz

    def yolla(kod, tur, metin, fiyat, ek=None):
        if tg.gonder(metin + "\n" + GECIKME_NOTU):
            kayit[f"{bugun}:{kod}:{tur}"] = ek or {"saat": f"{simdi:%H:%M}"}
            gecmis_yaz(kod, "gun_ici", tur, fiyat, metin)
            json_yaz(DURUM_YOLU, durum)
            if "--once" in sys.argv:

                print("GITHUB_ACTIONS_ONCE_DONE")

                os._exit(0)

            time.sleep(1.1)

    for kod, v in acik.items():
        dg, _ = gunluk_veri(kod)
        if dg is None:
            continue
        ort = v["maliyet"] / v["lot"]
        c = dg["Close"]
        f = float(c.iloc[-1])
        e50, eu = A._ema(c, A.ema_n(True)), A.ema_adi(True)
        hd = hedefler.get(kod, {})
        gstop = hd.get("stop") or float(dg["Low"].iloc[-6:-1].min())
        if (dg.index[-1].date() == simdi.date() and f"{bugun}:{kod}:E50" not in kayit
                and c.iloc[-2] >= e50.iloc[-2] and f < e50.iloc[-1]):
            yolla(kod, "E50", f"🔴 {kod}: {eu} ALTINA İNDİ ({simdi:%H:%M})\n   Fiyat {y(f)}, {eu} {y(float(e50.iloc[-1]))}. "
                  f"Elinizde {v['lot']} lot, ort. maliyet {y(ort)} (K/Z %{(f / ort - 1) * 100:+.1f}).\n   Çıkış: fiyat {eu} altında "
                  f"kalıyorsa trend bozuldu, çıkmayı değerlendirin; günlük stop'unuz {y(gstop)}"
                  f"{'' if f > gstop else ' (KIRILDI)'}. Gün içi uyarıdır: kapanış {eu} üstüne dönerse geçerliliği kalmaz.", f)
        gir_k, stp_k = f"{bugun}:{kod}:ORB", f"{bugun}:{kod}:ORBSTOP"
        if stp_k in kayit:
            continue
        df5 = orb_veri(kod)
        if df5 is None:
            continue
        p = orb_plan(df5, dg, ayar, carpan, v["lot"] * f)
        if not p:
            continue
        if gir_k not in kayit:
            if p["kosul"]:
                yolla(kod, "ORB", f"🚀 {kod}: ORB GİRİŞ KOŞULLARI SAĞLANDI ({p['saat']}) [📦 ELİNİZDE {v['lot']} lot]\n"
                      f"   Giriş {y(p['giris'])} (OR {y(p['or_low'])}-{y(p['or_high'])} tavanı kırıldı), ORB stop {y(p['stop'])} "
                      f"(OR orta noktası), hedef {y(p['hedef'])} (1.5R). İlave en çok {p['lot']} lot.\n"
                      f"   Gün içi plandır: ORB stop'u günlük stop'unuzdan ({y(gstop)}) ayrıdır; 17:40'a kadar kapatın.",
                      f, {"saat": p["saat"], "stop": p["stop"], "giris": p["giris"]})
        elif p["anlik"] <= kayit[gir_k]["stop"]:
            yolla(kod, "ORBSTOP", f"🛑 {kod}: ORB STOP KIRILDI ({p['saat']})\n   Fiyat {y(p['anlik'])}, ORB stop {y(kayit[gir_k]['stop'])} "
                  f"(giriş {y(kayit[gir_k]['giris'])}). ORB girişi yaptıysanız bu ilaveyi kapatın.", p["anlik"])


def calis(tg):
    ayar, hata = A.ayar_yukle(AYAR_YOLU)
    if hata:
        log(f"UYARI: {os.path.basename(AYAR_YOLU)} okunamadı ({hata}); varsayılan ayarlar kullanılıyor.")
    if A.liste_yukle(HISSELER_YOLU) is None:
        A.liste_kaydet(HISSELER_YOLU, A.VARSAYILAN_LISTE)
        log("hisseler.txt yoktu, varsayılan listeyle oluşturuldu.")
    durum = durum_yukle()
    liste = A.liste_yukle(HISSELER_YOLU) or []
    log(f"Başladı. İzleme listesi: {len(liste)} hisse. Kontrol saatleri: "
        f"{', '.join(s for _, _, s in kontrol_saatleri(ayar))} (hafta içi). Telegram komutları dinleniyor. Kapatmak için Ctrl+C.")
    asaat = aday_saati(ayar)
    log("Otomatik aday taraması: " + (f"hafta içi {asaat[0]:02d}:{asaat[1]:02d}" if asaat else "kapalı"))
    osaat = ozet_saati(ayar)
    log("Günlük portföy özeti: " + (f"hafta içi {osaat[0]:02d}:{osaat[1]:02d}" if osaat else "kapalı"))
    if durum["update_id"] is None:                        # ilk çalıştırma: bot oluşturulurken yazılan eski mesajları yok say
        eski = tg.guncellemeler(bekleme=0) or []
        if eski:
            durum["update_id"] = eski[-1]["update_id"] + 1
            log(f"{len(eski)} eski mesaj yok sayıldı.")
            json_yaz(DURUM_YOLU, durum)
    if "--once" not in sys.argv:
        tg.gonder(f"🤖 Uyarı programı başladı ({simdi_tr():%d.%m %H:%M}). {len(liste)} hisse izleniyor."
                  + (f" Aday taraması hafta içi her gün {asaat[0]:02d}:{asaat[1]:02d}'te kendiliğinden gelir." if asaat else "")
                  + (f" Portföy özeti {osaat[0]:02d}:{osaat[1]:02d}'te." if osaat else "")
                  + " Komutlar için /yardim yazın.")
    while True:
        _run_once = ('--once' in sys.argv)
        ayar, _ = A.ayar_yukle(AYAR_YOLU)                 # uygulamadan değişen kasa/risk ayarları anında alınır
        try:
            zamanlanmis_kontrol(tg, ayar, durum)
        except Exception as e:
            log("Kontrol hatası:", tg._temizle(e))
            json_yaz(DURUM_YOLU, durum)
        if _run_once:
            # --once her çalıştığında şartlı portföy durumu raporu (sinyal/al-sat koşulu olsun olmasın)
            try:
                _rapor_gonder(tg, ayar)
            except Exception as e:
                log("Portföy raporu hatası:", tg._temizle(e))
            print("GITHUB_ACTIONS_ONCE_DONE")
            os._exit(0)
        try:
            gun_ici_uyarilar(tg, ayar, durum)
        except Exception as e:
            log("Gün içi uyarı hatası:", tg._temizle(e))
        try:
            zamanlanmis_aday(tg, ayar, durum)
        except Exception as e:
            log("Zamanlanmış aday hatası:", tg._temizle(e))
            json_yaz(DURUM_YOLU, durum)
        try:
            zamanlanmis_ozet(tg, ayar, durum)
        except Exception as e:
            log("Zamanlanmış özet hatası:", tg._temizle(e))
            json_yaz(DURUM_YOLU, durum)
        guncel = tg.guncellemeler(offset=durum["update_id"], bekleme=20)
        if guncel is None:
            if "--once" in sys.argv:

                print("GITHUB_ACTIONS_ONCE_DONE")

                os._exit(0)

            time.sleep(15)
            continue
        for g in guncel:
            durum["update_id"] = g["update_id"] + 1
            m = g.get("message") or {}
            gonderen = (m.get("from") or {}).get("id")
            sohbet = (m.get("chat") or {}).get("id")
            if str(sohbet) != str(tg.chat_id) or str(gonderen) != str(tg.chat_id):
                log(f"Yetkisiz mesaj yok sayıldı (sohbet {sohbet}).")
                continue
            metin = m.get("text") or ""
            if not metin:
                continue
            log("Komut:", metin[:60])
            try:
                cevap = komut_isle(metin, tg, sohbet, ayar)
            except Exception as e:
                log("Komut hatası:", tg._temizle(e))
                cevap = "Komut işlenirken hata oluştu. Ayrıntı programın konsol penceresinde."
            if cevap:
                tg.gonder(cevap)
        if guncel:
            json_yaz(DURUM_YOLU, durum)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if "--aday" in sys.argv:
        ayar, _ = A.ayar_yukle(AYAR_YOLU)
        print(aday_metni(ayar))
        return 0
    tg = telegram_hazirla()
    if tg is None:
        return 1
    if "--aday-gonder" in sys.argv:
        ayar, _ = A.ayar_yukle(AYAR_YOLU)
        _, yazi = aday_tara(ayar)
        ok = tg.gonder("🕕 GÜNLÜK KAPANIŞ TARAMASI (elle deneme)\n" + yazi)
        log("Gönderildi." if ok else "Gönderilemedi (yukarıdaki hataya bakın).")
        return 0 if ok else 1
    if "--ozet-gonder" in sys.argv:
        ayar, _ = A.ayar_yukle(AYAR_YOLU)
        yazi = ozet_metni(degerlendir(ayar, tazele=True), ayar)
        ok = tg.gonder("(elle deneme)\n" + yazi) if yazi else tg.gonder("💼 Portföyde açık pozisyon yok.")
        log("Gönderildi." if ok else "Gönderilemedi (yukarıdaki hataya bakın).")
        return 0 if ok else 1
    if "--test" in sys.argv:
        ok = tg.gonder("✅ Deneme mesajı: bot ve sohbet kimliği çalışıyor. Komutlar için /yardim yazın.")
        log("Gönderildi." if ok else "Gönderilemedi (yukarıdaki hataya bakın).")
        return 0 if ok else 1
    if "--simdi" in sys.argv:
        ayar, _ = A.ayar_yukle(AYAR_YOLU)
        if A.liste_yukle(HISSELER_YOLU) is None:
            A.liste_kaydet(HISSELER_YOLU, A.VARSAYILAN_LISTE)
        kontrol_turu(tg, ayar, durum_yukle(), "gün içi elle", bayat_atla=False)
        return 0
    try:
        calis(tg)
    except KeyboardInterrupt:
        log("Durduruldu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# --once cikis kontrolu otomatik


# ALL_LOOPS_ONCE_EXIT

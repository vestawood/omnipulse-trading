"""Elle çizilen trend çizgilerini kullanıcı hesabına göre ayırır (analiz.py'nin trend işlevlerini değiştirir)."""
import hashlib
import json
import os
import re
import threading

import streamlit as st

import analiz as A

ADMIN_EMAIL = "trading@newsletter.vestawood.eu"
KLASOR = os.path.dirname(os.path.abspath(__file__))
ESKI_YOL = os.path.join(KLASOR, "trend_cizgileri.json")      # eski ortak dosya: yalnızca okunur
YENI_YOL = os.path.join(KLASOR, "trend_kullanici.json")      # {kullanıcı anahtarı: {hisse: [çizgiler]}}
ONEKLI = re.compile(r"([0-9a-f]{10})\.(.+)")                  # yerel kayıt sunucusundan gelen "anahtar.HISSE"
_kilit = threading.Lock()


def _ozet(metin):
    return hashlib.sha256(metin.strip().lower().encode("utf-8")).hexdigest()[:10]


ADMIN_ANAHTAR = _ozet(ADMIN_EMAIL)


def oturum():
    """(kullanıcı anahtarı, bulut mu). Oturum yoksa anahtar None."""
    u = st.session_state.get("auth_user") or {}
    kimlik, email = str(u.get("id") or ""), str(u.get("email") or "")
    if kimlik == "local":                       # Supabase'siz yerel kullanım: bilgisayarın sahibi
        return ADMIN_ANAHTAR, False
    if email and st.session_state.get("sb_access_token"):     # şifreyle doğrulanmış giriş
        return _ozet(email), True
    return (_ozet("dogrulanmamis:" + kimlik) if kimlik else None), True


def _hisse(kod):
    return A._trend_kod(str(kod or "").upper().replace(".IS", ""))


def _ayir(kod):
    m = ONEKLI.fullmatch(str(kod))
    return (m.group(1), _hisse(m.group(2))) if m else (oturum()[0], _hisse(kod))


def _yukle():
    """Yeni dosyayı okur; henüz yoksa eski düz kayıtları bir kez admin hesabına taşır."""
    try:
        with open(YENI_YOL, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        pass
    try:
        with open(ESKI_YOL, encoding="utf-8") as f:
            eski = json.load(f)
    except FileNotFoundError:
        eski = {}
    duz = {_hisse(k): v for k, v in eski.items() if isinstance(v, list)}
    tum = {ADMIN_ANAHTAR: duz}
    A._atomik_yaz(YENI_YOL, json.dumps(tum, ensure_ascii=False))
    return tum


def trend_oku(kod):
    anahtar, hisse = _ayir(kod)
    if not anahtar or not hisse:
        return []
    try:
        with _kilit:
            liste = _yukle().get(anahtar, {}).get(hisse) or []
    except Exception:
        return []
    return [c for c in liste if A._trend_gecerli(c)][:A.TREND_LIMIT]


def trend_yaz(kod, liste):
    anahtar, hisse = _ayir(kod)
    if not anahtar or not hisse or not isinstance(liste, list):
        raise ValueError("geçersiz kullanıcı/kod/liste")
    liste = [c for c in liste if A._trend_gecerli(c)][:A.TREND_LIMIT]
    with _kilit:
        tum = _yukle()                          # bozuk dosyada hata fırlar: üzerine yazılmaz
        tum.setdefault(anahtar, {})[hisse] = liste
        A._atomik_yaz(YENI_YOL, json.dumps(tum, ensure_ascii=False))
    return len(liste)


def _kullaniciya_ozel(asil):
    def grafik_verisi(*args, **kwargs):
        veri, son = asil(*args, **kwargs)
        t = veri.get("trend")
        if t:
            anahtar, bulut = oturum()
            hisse = _hisse(t["kod"])
            if not anahtar:
                veri["trend"] = None
            else:
                t.update(kod=f"{anahtar}.{hisse}", anahtar=f"bist_trend_{anahtar}_{hisse}",
                         kayit=trend_oku(hisse), bulut=bulut,
                         eski=f"bist_trend_{t['kod']}" if anahtar == ADMIN_ANAHTAR else "")
        return veri, son
    return grafik_verisi


def tarayici_duzelt(html):
    """Bulutta kullanıcının tarayıcı kaydı dosyadan önceliklidir; admin eski tarayıcı kaydını da okur."""
    return html.replace(
        "if(Array.isArray(T.kayit)&&T.kayit.length){",
        "if(Array.isArray(T.kayit)&&T.kayit.length&&!(T.bulut&&depolar.some(function(d)"
        "{return d.getItem(T.anahtar)!==null;}))){", 1).replace(
        "d.getItem(T.anahtar)||'[]'", "d.getItem(T.anahtar)||(T.eski&&d.getItem(T.eski))||'[]'", 1)


def kur():
    if not getattr(A, "_kullanici_trend", False):
        A.trend_oku, A.trend_yaz = trend_oku, trend_yaz
        A.grafik_verisi = _kullaniciya_ozel(A.grafik_verisi)
        A._kullanici_trend = True

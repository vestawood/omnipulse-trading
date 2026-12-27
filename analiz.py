"""BIST gün içi (5 dk) analiz fonksiyonları.
Streamlit'e bağlı değildir; app.py ile aynı klasörde durmalıdır."""
import json
import os
import re
import shutil
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

SEANS_BAR = 96   # 10:00-17:55 arası 5 dk'lık mum sayısı
OR_BAR = 3       # 10:00-10:15 aralığı = ilk 3 mum


# ---------------------------------------------------------------- yardımcılar
def fiyat_adimi(fiyat: float) -> float:
    """Borsa İstanbul pay fiyat adımı (tick) tablosu."""
    for ust, adim in [(20, 0.01), (50, 0.02), (100, 0.05), (250, 0.10),
                      (500, 0.25), (1000, 0.50), (2500, 1.00)]:
        if fiyat < ust:
            return adim
    return 2.50


def tikle(fiyat: float, yon: str = "yakin") -> float:
    adim = fiyat_adimi(fiyat)
    n = fiyat / adim
    if yon == "yukari":
        n = np.ceil(n - 1e-9)
    elif yon == "asagi":
        n = np.floor(n + 1e-9)
    else:
        n = round(n)
    return round(float(n) * adim, 2)


def bir_adim(fiyat: float, yon: int) -> float:
    """Fiyatı bir fiyat adımı (tick) yukarı (+1) veya aşağı (-1) kaydırır; adım bandı geçişlerinde doğru adımı kullanır
    (örn. 20,00 TL'den aşağı 19,99; 19,99'dan yukarı 20,00)."""
    adim = fiyat_adimi(fiyat) if yon > 0 else fiyat_adimi(fiyat - 1e-6)
    return tikle(fiyat + yon * adim, "yakin")


def sayi_oku(metin):
    """Elle girilen fiyatı sayıya çevirir: '312,50', '312.5', '1.234,50', '312,5 TL', '₺312,5'. Okunamazsa None."""
    t = str(metin).strip().replace(" ", "").replace("TL", "").replace("tl", "").replace("₺", "")
    if not t:
        return None
    if "," in t:
        t = t.replace(".", "").replace(",", ".")      # Türkçe biçim: nokta binlik, virgül ondalık
    try:
        v = float(t)
    except ValueError:
        return None
    return v if (v > 0 and np.isfinite(v)) else None


def girdi_kontrol(tavan: float, taban: float, fiyat: float, yahoo_fiyat: float):
    """Elle girilen değerler için yazım hatası uyarıları (boş liste = sorun görünmüyor)."""
    uyar = []
    if tavan <= taban:
        uyar.append("Tavan, tabandan büyük olmalı: iki değeri yer değiştirmiş olabilirsiniz.")
    elif (tavan - taban) / taban > 0.06:
        uyar.append(f"10:00-10:15 aralığı %{(tavan - taban) / taban * 100:.1f} geniş: yazım hatası veya olağandışı açılış olabilir.")
    for ad, v in (("Tavan", tavan), ("Taban", taban), ("Fiyat", fiyat)):
        a = fiyat_adimi(v)
        if abs(v / a - round(v / a)) > 1e-4:
            uyar.append(f"{ad} {v:.2f} TL, Borsa İstanbul fiyat adımına ({a:g} TL) uymuyor: aracı kurum ekranındaki değerle karşılaştırın.")
    if yahoo_fiyat > 0:
        for ad, v in (("Fiyat", fiyat), ("Tavan", tavan), ("Taban", taban)):
            if abs(v / yahoo_fiyat - 1) > 0.10:
                uyar.append(f"{ad} Yahoo'daki son fiyattan %{abs(v / yahoo_fiyat - 1) * 100:.0f} uzak "
                            f"(günlük fiyat sınırı ±%10): yazım hatası olabilir.")
    return uyar


def seans_filtrele(df: pd.DataFrame) -> pd.DataFrame:
    return df if df.empty else df.between_time("10:00", "17:55")


def slot_hesapla(saat: str) -> int:
    h, m = map(int, saat.split(":"))
    return (h * 60 + m - 600) // 5


def bugun_or(df: pd.DataFrame):
    """Verideki son işlem gününün 10:00-10:15 tavan/tabanı."""
    d = seans_filtrele(df)
    if d.empty:
        return None
    son = d.index[-1].date()
    g = d[d.index.date == son]
    if len(g) < OR_BAR:
        return None
    o = g.iloc[:OR_BAR]
    return {"tarih": son, "tavan": float(o["High"].max()), "taban": float(o["Low"].min())}


def vwap(df: pd.DataFrame) -> pd.Series:
    """Her gün sıfırlanan VWAP."""
    tp = (df["High"] + df["Low"] + df["Close"]) / 3
    gun = df.index.date
    pv = (tp * df["Volume"]).groupby(gun).cumsum()
    hacim = df["Volume"].groupby(gun).cumsum().replace(0, np.nan)
    return pv / hacim


def rvol(df: pd.DataFrame):
    """Bugünkü kümülatif hacim / geçmiş günlerin aynı saate kadarki ortalaması."""
    d = seans_filtrele(df)
    gruplar = [g for _, g in d.groupby(d.index.date)]
    if len(gruplar) < 6:
        return None
    bugun = gruplar[-1]
    n = len(bugun)
    gecmis = [g["Volume"].iloc[:n].sum() for g in gruplar[:-1] if len(g) >= n]
    if not gecmis or np.mean(gecmis) <= 0:
        return None
    return float(bugun["Volume"].sum() / np.mean(gecmis))


# ------------------------------------------------------------ geçmiş test (ORB)
def _tr(h, l, c):
    onceki = np.r_[c[0], c[:-1]]
    return np.maximum.reduce([h - l, np.abs(h - onceki), np.abs(l - onceki)])


def atr_son(df, n=14):
    """Son n adet 5 dk mumun ortalama gerçek aralığı (ATR)."""
    d = seans_filtrele(df)
    if len(d) < n + 1:
        return None
    return float(_tr(*(d[k].to_numpy() for k in ("High", "Low", "Close")))[-n:].mean())


def orb_backtest(df, stop_modu="or_orta", hedef_r=1.5, son_giris="14:00", maliyet=0.0005,
                 min_risk_yuzde=0.2, rvol_esik=0.0, giris_modu="kirilim", be_r=None,
                 maks_fitil=1.0, maks_kovalama=0.5, retest_bar=12):
    """Geçmiş her günde aynı kuralı uygular.
    Sinyal: 10:15'ten sonra 5 dk mum kapanışı OR tavanının üstünde + filtreler:
      - rvol_esik: o ana kadarki kümülatif hacim / önceki günlerin aynı ana kadarki ortalaması (0 = kapalı)
      - maks_fitil: üst fitil / mum aralığı en çok bu oran (1.0 = kapalı); uzun üst fitil sahte kırılım işaretidir
      - maks_kovalama: giriş, OR tavanından en çok bu kadar R uzakta (kırılım modunda)
    giris_modu:
      'kirilim': sinyalden SONRAKİ mumun açılışından gir.
      'retest' : kırılımdan sonra fiyat OR tavanına geri dönüp (retest_bar mum içinde) üstünde kapatırsa,
                 sonraki mum açılışından gir. Tavan altında kapanış = sahte kırılım, işlem yok.
    Stop: 'or_orta' | 'or_alt' | 'or_atr' (OR tabanı - 0.5 x ATR14). Hedef: hedef_r x risk.
    be_r: örn. 1.0 ise fiyat +1R görünce stop girişe çekilir (sonraki mumdan itibaren geçerli).
    Aynı mumda hem stop hem hedef görülürse stop sayılır. Açık kalan işlem 17:55 kapanışında kapanır.
    maliyet: tek yön oran (0.0005 = %0.05, komisyon + kayma)."""
    d = seans_filtrele(df)
    sonuc, gun_sayisi, gecmis_kum = [], 0, []
    for gun, g in d.groupby(d.index.date):
        if len(g) < 60:
            continue
        gun_sayisi += 1
        o, h, l, c, v = (g[k].to_numpy() for k in ("Open", "High", "Low", "Close", "Volume"))
        kum = np.cumsum(v)
        onceki_kum = gecmis_kum[-20:]
        gecmis_kum.append(kum)
        saatler = g.index.strftime("%H:%M")
        or_h, or_l = h[:OR_BAR].max(), l[:OR_BAR].min()
        tr = _tr(h, l, c)

        def stop_at(i):
            if stop_modu == "or_orta":
                return (or_h + or_l) / 2
            if stop_modu == "or_alt":
                return or_l
            return or_l - 0.5 * tr[max(0, i - 13):i + 1].mean()

        def rvol_at(i):
            gec = [k[i] for k in onceki_kum if len(k) > i]
            if len(gec) < 5 or np.mean(gec) <= 0:
                return None
            return kum[i] / np.mean(gec)

        giris_i, stop, i0 = None, None, None
        for i in range(OR_BAR, len(g) - 1):
            if saatler[i] > son_giris:
                break
            if c[i] <= or_h:
                continue
            aralik = h[i] - l[i]
            if aralik > 0 and (h[i] - max(o[i], c[i])) / aralik > maks_fitil:
                continue
            if rvol_esik > 0:
                rv = rvol_at(i)
                if rv is None or rv < rvol_esik:
                    continue
            stop_i = stop_at(i)
            if giris_modu == "kirilim":
                r0 = or_h - stop_i
                if r0 > 0 and (o[i + 1] - or_h) / r0 > maks_kovalama:
                    continue
                giris_i, stop = i + 1, stop_i
            else:
                i0, stop = i, stop_i
            break
        if giris_modu == "retest" and i0 is not None:
            for k in range(i0 + 1, min(i0 + 1 + retest_bar, len(g) - 1)):
                if saatler[k] > son_giris or c[k] <= or_h:
                    break                      # tutunamadı veya saat geçti: işlem yok
                if l[k] <= or_h * 1.0005:
                    giris_i = k + 1
                    break
        if giris_i is None:
            continue
        giris = o[giris_i]
        risk = giris - stop
        if risk <= 0 or risk / giris * 100 < min_risk_yuzde:
            continue
        hedef = giris + hedef_r * risk
        stop_cur, tasindi = stop, False
        cikis, sebep = c[-1], "kapanış"
        for k in range(giris_i, len(g)):
            etiket = "başabaş" if tasindi else "stop"
            if o[k] <= stop_cur:
                cikis, sebep = o[k], etiket
                break
            if l[k] <= stop_cur:
                cikis, sebep = stop_cur, etiket
                break
            if h[k] >= hedef:
                cikis, sebep = max(hedef, o[k]), "hedef"
                break
            if be_r and not tasindi and h[k] >= giris + be_r * risk:
                stop_cur, tasindi = giris, True
        net = cikis - giris - maliyet * (giris + cikis)
        sonuc.append({"Tarih": gun, "Giriş Saati": saatler[giris_i], "Giriş": round(giris, 2),
                      "Stop": round(stop, 2), "Hedef": round(hedef, 2),
                      "Çıkış": round(cikis, 2), "Sebep": sebep, "R": round(net / risk, 3)})
    return pd.DataFrame(sonuc), gun_sayisi


def ozet(islemler: pd.DataFrame, gun_sayisi: int):
    if islemler.empty:
        return None
    r = islemler["R"]
    n = len(r)
    kazanc, kayip = r[r > 0].sum(), -r[r < 0].sum()
    hata = float(r.std(ddof=1) / np.sqrt(n)) if n > 1 else float("nan")
    ort = float(r.mean())
    return {
        "islem": n, "gun": gun_sayisi,
        "kazanma": float((r > 0).mean() * 100),
        "ort_r": ort, "hata": hata, "toplam_r": float(r.sum()),
        "pf": float(kazanc / kayip) if kayip > 0 else float("inf"),
        # 2 standart hata sıfırın üstündeyse ve yeterli işlem varsa "anlamlı"
        "anlamli": bool(n >= 20 and not np.isnan(hata) and ort - 2 * hata > 0),
    }


def parametre_tara(df, maliyet=0.0005, min_risk_yuzde=0.2, egitim_orani=0.7):
    """Kombinasyonları dener. Günlerin ilk %70'i EĞİTİM, son %30'u SINAMA olarak ayrılır.
    Sıralama sadece eğitim sonucuna göre yapılır; sınama sonucu 'gerçek dünyaya en yakın' tahmindir.
    Dönen: (tablo, özet). Özet: eğitimde en iyi 10 kombinasyonun sınamadaki ortalaması."""
    d = seans_filtrele(df)
    gunler = sorted(set(d.index.date))
    if len(gunler) < 25:
        return pd.DataFrame(), None
    kesim = gunler[int(len(gunler) * egitim_orani) - 1]
    satirlar = []
    for stop_modu in ("or_orta", "or_alt", "or_atr"):
        for hedef_r in (1.0, 1.5, 2.0):
            for son_giris in ("12:30", "14:00"):
                for rv in (0.0, 1.2):
                    for gm in ("kirilim", "retest"):
                        for be in (None, 1.0):
                            if be is not None and be >= hedef_r:
                                continue
                            t, _ = orb_backtest(df, stop_modu, hedef_r, son_giris, maliyet, min_risk_yuzde,
                                                rvol_esik=rv, giris_modu=gm, be_r=be)
                            if t.empty:
                                continue
                            e_, s_ = t[t["Tarih"] <= kesim]["R"], t[t["Tarih"] > kesim]["R"]
                            satirlar.append({
                                "Stop": stop_modu, "Hedef (R)": hedef_r, "En geç giriş": son_giris,
                                "Min RVOL": rv, "Giriş": gm, "Başabaş": "1R" if be else "-",
                                "Eğitim n": len(e_), "Eğitim ort R": round(float(e_.mean()), 3) if len(e_) else np.nan,
                                "Sınama n": len(s_), "Sınama ort R": round(float(s_.mean()), 3) if len(s_) else np.nan,
                                "Sınama ± hata": round(float(s_.std(ddof=1) / np.sqrt(len(s_))), 3) if len(s_) > 1 else np.nan})
    if not satirlar:
        return pd.DataFrame(), None
    tablo = pd.DataFrame(satirlar)
    uygun = tablo[tablo["Eğitim n"] >= 8].sort_values("Eğitim ort R", ascending=False)
    ilk = uygun.head(10)
    ilk_s = ilk[ilk["Sınama n"] >= 3]["Sınama ort R"]
    tum_s = tablo[tablo["Sınama n"] >= 3]["Sınama ort R"]
    ozet_ = {"kesim": kesim, "kombinasyon": len(tablo),
             "ilk10_sinama_ort": float(ilk_s.mean()) if len(ilk_s) else np.nan,
             "ilk10_sinama_pozitif": float((ilk_s > 0).mean() * 100) if len(ilk_s) else np.nan,
             "tum_sinama_ort": float(tum_s.mean()) if len(tum_s) else np.nan}
    return uygun.reset_index(drop=True), ozet_


# ------------------------------------------------------------------ simülasyon
def slot_havuzu(df: pd.DataFrame) -> pd.DataFrame:
    """Her 5 dk'lık mumun (aynı gün içi) bir önceki kapanışa göre getirisi, yüksek ve alçak oranı.
    Günün ilk mumu (gece boşluğu) dahil edilmez."""
    d = seans_filtrele(df)
    if d.empty:
        return pd.DataFrame()
    onceki = d["Close"].groupby(d.index.date).shift(1)
    h = pd.DataFrame({
        "c": (d["Close"] / onceki - 1).to_numpy(),
        "h": (d["High"] / onceki - 1).to_numpy(),
        "l": (d["Low"] / onceki - 1).to_numpy(),
        "slot": ((d.index.hour * 60 + d.index.minute - 600) // 5).to_numpy(),
    }, index=d.index)
    return h.dropna()


def simulasyon(df, giris, stop, hedef, baslangic_slot, n_sim=10000,
               maliyet=0.0005, trend_sifirla=True, seed=7):
    """Günün kalanını, aynı saat dilimindeki gerçek 5 dk mumlarından (kapanış + yüksek + alçak)
    rastgele çekerek n_sim kez oynatır. Stop/hedef mum içi yüksek/alçak ile kontrol edilir,
    aynı mumda ikisi de görülürse stop sayılır. trend_sifirla=True ise geçmiş dönemin
    ortalama yükseliş/düşüş eğilimi (drift) çıkarılır; aksi halde simülasyon 'son ay yükseldi,
    yine yükselir' demiş olur."""
    havuz = slot_havuzu(df)
    if len(havuz) < 300 or giris <= stop:
        return None
    gruplar = {s: g[["c", "h", "l"]].to_numpy() for s, g in havuz.groupby("slot")}
    rng = np.random.default_rng(seed)
    fiyat = np.full(n_sim, float(giris))
    canli = np.ones(n_sim, dtype=bool)
    hedef_say = stop_say = 0
    for s in range(baslangic_slot, SEANS_BAR):
        p = gruplar.get(s)
        if p is None or len(p) < 5:
            continue
        kayma = p[:, 0].mean() if trend_sifirla else 0.0   # her saat diliminin kendi eğilimini çıkar
        sec = p[rng.integers(0, len(p), n_sim)] - kayma
        c = sec[:, 0]
        hi, lo = np.maximum(sec[:, 1], c), np.minimum(sec[:, 2], c)
        yuksek, dusuk = fiyat * (1 + hi), fiyat * (1 + lo)
        stop_mu = canli & (dusuk <= stop)
        hedef_mu = canli & (yuksek >= hedef) & ~stop_mu
        stop_say += int(stop_mu.sum())
        hedef_say += int(hedef_mu.sum())
        canli &= ~(stop_mu | hedef_mu)
        fiyat = fiyat * (1 + c)
    acik = int(canli.sum())
    risk = giris - stop
    acik_r_toplam = float(((fiyat[canli] - giris) / risk).sum()) if acik else 0.0
    r_hedef = (hedef - giris) / risk
    maliyet_r = maliyet * 2 * giris / risk
    beklenen = (hedef_say * r_hedef - stop_say + acik_r_toplam) / n_sim - maliyet_r
    return {"hedef_yuzde": round(hedef_say / n_sim * 100, 1),
            "stop_yuzde": round(stop_say / n_sim * 100, 1),
            "acik_yuzde": round(acik / n_sim * 100, 1),
            "beklenen_r": round(beklenen, 3), "ornek": len(havuz)}


# ----------------------------------------------------------------------- haber
OLUMLU = [r"\bk[aâ]r\b", r"\bk[aâ]rı\b", r"\brekor", r"\banlaşma", r"\bihale", r"\btemettü",
          r"\bbüyü", r"\bartış", r"\bonay", r"\bsipariş", r"\byüksel", r"\bhedef fiyat", r"\biş birliği"]
OLUMSUZ = [r"\bzarar", r"\bdüşüş", r"\bceza", r"\biptal", r"\bborç", r"\bsatış baskısı",
           r"\bkayıp", r"\bgeriledi", r"\bsoruşturma", r"\bdava", r"\bkonkordato"]


def baslik_puani(baslik: str) -> int:
    t = baslik.lower().replace("i̇", "i")
    return sum(bool(re.search(k, t)) for k in OLUMLU) - sum(bool(re.search(k, t)) for k in OLUMSUZ)


def haber_getir(kod: str, adet: int = 6, zaman_asimi: int = 6):
    sorgu = urllib.parse.quote(f"{kod} hisse when:2d")
    url = f"https://news.google.com/rss/search?q={sorgu}&hl=tr&gl=TR&ceid=TR:tr"
    haberler, toplam = [], 0
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=zaman_asimi) as resp:
            kok = ET.fromstring(resp.read())
        for it in kok.findall("./channel/item")[:adet]:
            b = it.find("title").text or ""
            p = baslik_puani(b)
            toplam += p
            etiket = "🟢 Olumlu" if p > 0 else ("🔴 Olumsuz" if p < 0 else "⚪ Nötr")
            haberler.append({"Tarih": (it.find("pubDate").text or "")[:16], "Durum": etiket,
                             "Başlık": b, "Link": it.find("link").text})
    except Exception:
        pass
    yorum = ("🟢 Haber akışı olumlu" if toplam > 0 else
             "🔴 Haber akışı olumsuz" if toplam < 0 else "⚪ Haber akışı nötr / bulunamadı")
    return haberler, yorum, toplam


# ============================================================ günlük bağlam
CCI_ESIK = 125     # yalnızca geriye dönük uyum için; kurallar eşiği gosterge_ayar.json'dan (cci_esik()) okur


# ============================================================ gösterge ayarları (gosterge_ayar.json)
# Tek kaynak: grafik, AL/SAT kuralları, piyasa nabzı, Telegram mesajları ve aday taraması aynı değerleri okur.
# Dosya yoksa ya da bozuksa varsayılanlar (aşağıdaki değerler = v1.13'teki sabitler) kullanılır, program kapanmaz.
# 'goster' YALNIZCA grafikten gizler; kurallar etkilenmez. Uzunluk/eşik ise kuralları da değiştirir (EMA'lar, Bollinger, CCI, RSI).
GOSTERGE_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gosterge_ayar.json")
GOSTERGE_VARSAYILAN = {
    "bollinger": {"goster": True, "n": 20, "k": 2.0, "renk_ust": "#ef4444", "renk_orta": "#ffff00", "renk_alt": "#16a34a",
                  "renk_zemin": "#3b82f6", "zemin": 10},
    "ema_kisa": {"goster": True, "n": 12, "renk": "#3b82f6"},
    "ema_uzun": {"goster": True, "n": 50, "renk": "#d8a7d8"},
    "sma_kisa": {"goster": True, "n": 14, "renk": "#06b6d4"},
    "sma_uzun": {"goster": True, "n": 50, "renk": "#92400e"},
    "vwap": {"goster": True, "renk": "#f97316"},
    "hacim": {"goster": True},
    "cci": {"goster": True, "n": 20, "esik": 125, "renk": "#2563eb"},
    "rsi": {"goster": True, "n": 14, "renk": "#ca8a04"},
    "momentum": {"goster": True, "n": 10, "renk": "#2962ff"},
    # elle çizilen trend çizgileri: araç çubuğu açık/kapalı; yeni çizginin rengi, kalınlığı (px), sağa uzatma (açık/kapalı), son mumdan
    # sonra kaç bar ileri uzasın, sola uzatma
    "trend": {"goster": True, "renk": "#2563eb", "kalinlik": 1, "uzat": True, "ileri": 20, "sola": False},
}
GOSTERGE_SINIR = {("bollinger", "zemin"): (0, 100), ("bollinger", "n"): (5, 100), ("bollinger", "k"): (0.5, 5.0), ("ema_kisa", "n"): (2, 300),
                  ("ema_uzun", "n"): (3, 400), ("sma_kisa", "n"): (2, 300), ("sma_uzun", "n"): (3, 400),
                  ("cci", "n"): (5, 100), ("cci", "esik"): (50, 300), ("rsi", "n"): (2, 50), ("momentum", "n"): (2, 60),
                  ("trend", "kalinlik"): (1, 3), ("trend", "ileri"): (0, 60)}
GOSTERGE_ADI = {"bollinger": "Bollinger", "ema_kisa": "Kısa EMA", "ema_uzun": "Uzun EMA", "sma_kisa": "Kısa SMA",
                "sma_uzun": "Uzun SMA", "vwap": "VWAP", "hacim": "Hacim", "cci": "CCI", "rsi": "RSI", "momentum": "Momentum",
                "trend": "Trend çizgileri"}
_RENK_DESEN = re.compile(r"^#[0-9a-fA-F]{6}$")
_g_onb = {"imza": None, "ayar": None, "hata": []}


def gosterge_dogrula(ham):
    """Ham sözlüğü (dosyadan ya da arayüzden) doğrular. Döner: (temiz ayar, hata listesi). Eksik/geçersiz alan varsayılana
    döner ve hata listesine yazılır; hiçbir zaman istisna fırlatmaz. Kısa ortalama uzundan küçük olmalıdır."""
    temiz, hatalar = {}, []
    ham = ham if isinstance(ham, dict) else {}
    for ad, varsayilan in GOSTERGE_VARSAYILAN.items():
        kaynak = ham.get(ad)
        if kaynak is not None and not isinstance(kaynak, dict):
            hatalar.append(f"{GOSTERGE_ADI[ad]}: bölüm okunamadı, varsayılan kullanıldı")
        kaynak = kaynak if isinstance(kaynak, dict) else {}
        blok = {}
        for alan, v0 in varsayilan.items():
            v, gecerli, yeni = kaynak.get(alan, v0), False, v0
            if isinstance(v0, bool):
                if isinstance(v, bool):
                    gecerli, yeni = True, v
            elif alan.startswith("renk"):
                if isinstance(v, str) and _RENK_DESEN.match(v.strip()):
                    gecerli, yeni = True, v.strip().lower()
            elif isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf"):
                if isinstance(v0, float):
                    gecerli, yeni = True, round(float(v), 2)
                elif float(v).is_integer():
                    gecerli, yeni = True, int(v)
            sinir = GOSTERGE_SINIR.get((ad, alan))
            if gecerli and sinir and not (sinir[0] <= yeni <= sinir[1]):
                gecerli = False
            if not gecerli:
                if alan in kaynak:
                    hatalar.append(f"{GOSTERGE_ADI[ad]} / {alan}: geçersiz değer ({kaynak[alan]!r}); izin verilen aralık "
                                   f"{sinir[0]}-{sinir[1]}" if sinir and alan in ("n", "k", "esik") else
                                   f"{GOSTERGE_ADI[ad]} / {alan}: geçersiz değer ({kaynak[alan]!r})")
                yeni = v0
            blok[alan] = yeni
        temiz[ad] = blok
    if temiz["bollinger"]["renk_orta"] == "#eab308":            # v1.29: eski varsayılan orta çizgi rengi → tam sarı
        temiz["bollinger"]["renk_orta"] = GOSTERGE_VARSAYILAN["bollinger"]["renk_orta"]
    for kisa, uzun in (("ema_kisa", "ema_uzun"), ("sma_kisa", "sma_uzun")):
        if temiz[kisa]["n"] >= temiz[uzun]["n"]:
            hatalar.append(f"{GOSTERGE_ADI[kisa]} ({temiz[kisa]['n']}) uzun olandan ({temiz[uzun]['n']}) küçük olmalı")
            temiz[kisa]["n"], temiz[uzun]["n"] = GOSTERGE_VARSAYILAN[kisa]["n"], GOSTERGE_VARSAYILAN[uzun]["n"]
    return temiz, hatalar


def gosterge_yukle(yol=None):
    """gosterge_ayar.json'u okur. Döner: (ayar, hata listesi). Dosya yoksa varsayılanlar ve hatasız; bozuksa varsayılanlar + hata."""
    yol = yol or GOSTERGE_YOLU
    try:
        with open(yol, encoding="utf-8-sig") as f:
            ham = json.load(f)
    except FileNotFoundError:
        return gosterge_dogrula({})[0], []
    except (OSError, ValueError) as e:
        return gosterge_dogrula({})[0], [f"gosterge_ayar.json okunamadı ({str(e)[:80]}); varsayılanlar kullanılıyor"]
    return gosterge_dogrula(ham)


def _gosterge_imza(yol):
    try:
        st_ = os.stat(yol)
        return (yol, st_.st_mtime_ns, st_.st_size)
    except OSError:
        return (yol, None, None)


def gosterge_ayar(yol=None):
    """Geçerli gösterge ayarı (dosya değişince otomatik yenilenir; hem uygulama hem bot bir sonraki çağrıda yeni değeri görür).
    DÖNEN SÖZLÜĞÜ DEĞİŞTİRMEYİN (önbelleğe bağlıdır); düzenlemek için kopyasını alın."""
    yol = yol or GOSTERGE_YOLU
    imza = _gosterge_imza(yol)
    if _g_onb["imza"] != imza or _g_onb["ayar"] is None:
        ayar, hata = gosterge_yukle(yol)
        _g_onb.update(imza=imza, ayar=ayar, hata=hata)
    return _g_onb["ayar"]


def gosterge_hatalari():
    """Son okumadaki uyarılar (bozuk dosya, geçersiz değer). Boşsa sorun yok."""
    gosterge_ayar()
    return list(_g_onb["hata"])


def gosterge_kaydet(ayar, yol=None):
    """Doğrular ve atomik yazar. Döner: (başarılı mı, hata listesi). Hata varsa HİÇBİR ŞEY yazılmaz."""
    temiz, hatalar = gosterge_dogrula(ayar)
    if hatalar:
        return False, hatalar
    _atomik_yaz(yol or GOSTERGE_YOLU, json.dumps(temiz, ensure_ascii=False, indent=2) + "\n")
    _g_onb["imza"] = None                                      # bir sonraki okumada dosyadan yenile
    return True, []


def gosterge_hesap_imzasi(ayar=None):
    """Hesabı (kural sonuçlarını) etkileyen değerler; değişince önbellekteki araştırma sonuçları eskir. Yalnızca görünüm
    (goster, renk, SMA, VWAP, hacim, momentum) bu imzaya girmez."""
    g = ayar or gosterge_ayar()
    return (g["bollinger"]["n"], g["bollinger"]["k"], g["ema_kisa"]["n"], g["ema_uzun"]["n"],
            g["cci"]["n"], g["cci"]["esik"], g["rsi"]["n"])


def cci_esik():
    return int(gosterge_ayar()["cci"]["esik"])


def ema_n(uzun=False):
    return int(gosterge_ayar()["ema_uzun" if uzun else "ema_kisa"]["n"])


def ema_adi(uzun=False):
    """'EMA12' / 'EMA50' (ayara göre). Mesajlarda sabit yazı yerine bu kullanılır."""
    return f"EMA{ema_n(uzun)}"


def _ema(seri, n):
    return seri.ewm(span=n, adjust=False).mean()


def _koyulastir(renk, oran=0.25):
    """Yazı okunabilsin diye çizgi rengini biraz koyulaştırır (açık pembe gibi renkler beyazda okunmaz)."""
    r_, g_, b_ = (int(renk[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(int(round(x * (1 - oran))) for x in (r_, g_, b_))


def bollinger(kapanis: pd.Series, n=None, k=None):
    """(orta, üst, alt, %B). TradingView ile aynı: popülasyon standart sapması. n ve k verilmezse ayardan (varsayılan 20 ve 2)."""
    g = gosterge_ayar()["bollinger"]
    n, k = int(n or g["n"]), float(g["k"] if k is None else k)
    orta = kapanis.rolling(n).mean()
    std = kapanis.rolling(n).std(ddof=0)
    ust, alt = orta + k * std, orta - k * std
    return orta, ust, alt, (kapanis - alt) / (ust - alt)


def cci(df: pd.DataFrame, n=None) -> pd.Series:
    n = int(n or gosterge_ayar()["cci"]["n"])                   # varsayılan 20
    tp = (df["High"] + df["Low"] + df["Close"]) / 3
    sapma = tp.rolling(n).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    return (tp - tp.rolling(n).mean()) / (0.015 * sapma.replace(0, np.nan))


def rsi(kapanis: pd.Series, n=None) -> pd.Series:
    n = int(n or gosterge_ayar()["rsi"]["n"])                   # varsayılan 14
    fark = kapanis.diff()
    kazanc = fark.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    kayip = (-fark.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return (100 - 100 / (1 + kazanc / kayip)).fillna(50)


def daily_rvol(df: pd.DataFrame, n: int = 20) -> float | None:
    """Bugünkü hacim / önceki n günlük ortalama hacim (RVOL). Eksik veri varsa None."""
    v = df["Volume"]
    if len(v) < n + 1:
        return None
    onceki_ort = v.iloc[-n - 1:-1].mean()
    if onceki_ort <= 0 or np.isnan(onceki_ort):
        return None
    return float(v.iloc[-1] / onceki_ort)


def grafik_verisi(df, giris=None, stop=None, hedef=None, vwap_goster=False, canli=None, n=150, kod=None):
    """Fiyat grafiği için JSON'a çevrilebilir veri: mumlar + AYARDA AÇIK çizgiler (Bollinger, EMA, SMA, VWAP) + hacim +
    AÇIK bölmeler (CCI, RSI, Momentum). Renk, uzunluk ve açık/kapalı durumu gosterge_ayar.json'dan gelir.
    kod verilirse ve 'trend' açıksa grafikte trend çizgisi araç çubuğu çıkar; çizgiler tarayıcıda (localStorage) hisse kodu
    anahtarıyla saklanır. Döner: (veri, son). son: başlık altı özet değerleri (NaN olabilir, JSON'a girmez)."""
    g = gosterge_ayar()
    d = df.tail(n)
    zamanlar = [int(ts.timestamp()) + 10800 for ts in d.index]     # grafikte Türkiye saati görünsün
    kap = df["Close"]

    def r(v, k=2):
        return None if pd.isna(v) else round(float(v), k)

    def ser(seri, k=2):
        return [({"time": t, "value": r(v, k)} if pd.notna(v) else {"time": t}) for t, v in zip(zamanlar, seri.tail(n))]

    seriler, ov, lg_ek, son = {}, [], {}, {}

    def cizgi(anahtar, ad, renk, kalinlik, seri, grup, pb=False, yazida=True):
        seriler[anahtar] = ser(seri)
        ov.append({"k": anahtar, "ad": ad, "renk": renk, "yazi": _koyulastir(renk), "w": kalinlik, "g": grup,
                   "pb": pb, "leg": yazida})
        lg_ek[anahtar] = (seri.tail(n), 2)

    zemin_rgba = None
    b = g["bollinger"]
    if b["goster"]:
        orta, ust, alt, pctb = bollinger(kap)
        cizgi("bbu", "BB üst", b["renk_ust"], 2, ust, "bb")
        cizgi("bbm", "orta", b["renk_orta"], 2, orta, "bb")      # v1.29: bir tık kalın (1 → 2 px)
        cizgi("bbl", "alt", b["renk_alt"], 2, alt, "bb", pb=True)
        lg_ek["pctb"] = (pctb.tail(n), 2)
        son["pctb"] = float(pctb.iloc[-1])
        if b["zemin"] > 0:
            hx = b["renk_zemin"].lstrip("#")
            zemin_rgba = "rgba(%d,%d,%d,%.2f)" % (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), b["zemin"] / 100)
    for anahtar, bolum in (("ek", "ema_kisa"), ("eu", "ema_uzun")):
        e = g[bolum]
        if e["goster"]:
            cizgi(anahtar, f"EMA{e['n']}", e["renk"], 1, _ema(kap, e["n"]), "ema")
    for anahtar, bolum in (("sk", "sma_kisa"), ("su", "sma_uzun")):
        e = g[bolum]
        if e["goster"]:
            cizgi(anahtar, f"SMA{e['n']}", e["renk"], 1, kap.rolling(e["n"]).mean(), "sma")
    if vwap_goster and g["vwap"]["goster"]:
        cizgi("vwap", "VWAP", g["vwap"]["renk"], 2, vwap(df), "vwap", yazida=False)

    mumlar = [{"time": t, "open": r(o), "high": r(h), "low": r(l), "close": r(c)}
              for t, o, h, l, c in zip(zamanlar, d["Open"], d["High"], d["Low"], d["Close"])]
    seviyeler = [{"p": r(d["Low"].tail(20).min()), "c": "#16a34a", "w": 1, "s": 2, "t": "Destek"},
                 {"p": r(d["High"].tail(20).max()), "c": "#dc2626", "w": 1, "s": 2, "t": "Direnç"}]
    if giris and stop and hedef:
        seviyeler += [{"p": giris, "c": "#16a34a", "w": 1, "s": 0, "t": "Giriş"},
                      {"p": stop, "c": "#dc2626", "w": 1, "s": 2, "t": "Stop"},
                      {"p": hedef, "c": "#16a34a", "w": 1, "s": 2, "t": "Hedef"}]
    if canli:
        seviyeler.append({"p": float(canli), "c": "#7c3aed", "w": 1, "s": 0, "t": "Canlı"})

    vol_veri, vol_ort = None, None
    if g["hacim"]["goster"]:
        vol_ort = df["Volume"].rolling(20).mean().tail(n)
        vol_veri = [{"time": t, "value": float(v), "color": ("rgba(22,163,74,0.45)" if c_ >= o_ else "rgba(220,38,38,0.45)")}
                    for t, v, c_, o_ in zip(zamanlar, d["Volume"], d["Close"], d["Open"])]

    esik = int(g["cci"]["esik"])
    panes, lk_seri = [], {}
    if g["cci"]["goster"]:
        c = g["cci"]
        cc = cci(df)
        veri_cci = [({"time": t, "value": r(v, 1), "color": "#ef4444" if v > esik else ("#16a34a" if v < -esik else c["renk"])}
                     if pd.notna(v) else {"time": t}) for t, v in zip(zamanlar, cc.tail(n))]
        panes.append({"k": "cci", "ad": f"CCI({c['n']})", "title": "CCI", "renk": c["renk"], "yazi": _koyulastir(c["renk"]),
                      "h": 150, "dec": 0, "data": veri_cci, "band": [-esik, esik], "bandrenk": "rgba(37,99,235,0.13)",
                      "not": f"(±{esik} eşik)",
                      "levels": [{"p": esik, "c": "#94a3b8", "w": 1, "s": 2, "lab": True},
                                 {"p": -esik, "c": "#94a3b8", "w": 1, "s": 2, "lab": True},
                                 {"p": 0, "c": "#cbd5e1", "w": 1, "s": 0, "lab": False}]})
        lg_ek["cci"], lk_seri["cci"], son["cci"] = (cc.tail(n), 0), (cc.tail(n), 1), float(cc.iloc[-1])
    if g["rsi"]["goster"]:
        c = g["rsi"]
        rs = rsi(kap)
        panes.append({"k": "rsi", "ad": f"RSI({c['n']})", "title": "RSI", "renk": c["renk"], "yazi": _koyulastir(c["renk"]),
                      "h": 175, "dec": 1, "data": ser(rs, 1), "band": [30, 70], "bandrenk": "rgba(234,179,8,0.10)",
                      "not": "(30 / 70)",
                      "levels": [{"p": 70, "c": "#ef4444", "w": 1, "s": 2, "lab": True},
                                 {"p": 30, "c": "#16a34a", "w": 1, "s": 2, "lab": True},
                                 {"p": 50, "c": "#cbd5e1", "w": 1, "s": 0, "lab": False}]})
        lg_ek["rsi"], lk_seri["rsi"], son["rsi"] = (rs.tail(n), 1), (rs.tail(n), 1), float(rs.iloc[-1])
    if g["momentum"]["goster"]:
        c = g["momentum"]
        mom = kap - kap.shift(c["n"])                                # TradingView Momentum: kaynak kapanış
        panes.append({"k": "mom", "ad": f"Momentum({c['n']})", "title": "MOM", "renk": c["renk"], "yazi": _koyulastir(c["renk"]),
                      "h": 150, "dec": 2, "data": ser(mom), "band": None, "bandrenk": None,
                      "not": f"(kapanış − {c['n']} bar önceki kapanış; 0 üstü ivme yukarı)",
                      "levels": [{"p": 0, "c": "#94a3b8", "w": 1, "s": 2, "lab": False}]})
        lg_ek["mom"], lk_seri["mom"], son["mom"] = (mom.tail(n), 2), (mom.tail(n), 2), float(mom.iloc[-1])

    legend, lookup = {}, {}
    for i, t in enumerate(zamanlar):
        c_ = float(d["Close"].iloc[i])
        lg = {"o": r(d["Open"].iloc[i]), "h": r(d["High"].iloc[i]), "l": r(d["Low"].iloc[i]), "c": r(c_)}
        for anahtar, (seri_, ond) in lg_ek.items():
            lg[anahtar] = r(seri_.iloc[i], ond)
        if vol_veri is not None:
            lg["v"] = float(d["Volume"].iloc[i])
            lg["rv"] = r(d["Volume"].iloc[i] / vol_ort.iloc[i]) if vol_ort.iloc[i] and pd.notna(vol_ort.iloc[i]) else None
        legend[str(t)] = lg
        lookup[str(t)] = {"c": c_, **{k_: r(s_.iloc[i], ond) for k_, (s_, ond) in lk_seri.items()}}
    kod_temiz = re.sub(r"[^A-Za-z0-9._-]", "", str(kod or ""))[:20]
    tr = g["trend"]
    trend = ({"renk": tr["renk"], "anahtar": "bist_trend_" + kod_temiz, "kalinlik": tr["kalinlik"], "uzat": tr["uzat"],
              "ileri": tr["ileri"], "sola": tr["sola"], "kod": kod_temiz, "port": TREND_PORT,
              "kayit": trend_oku(kod_temiz)}
             if tr["goster"] and kod_temiz and len(zamanlar) >= 2 else None)
    veri = {"times": zamanlar, "candles": mumlar, "vol": vol_veri, "s": seriler, "ov": ov, "panes": panes,
            "levels": seviyeler, "esik": esik, "lookup": lookup, "legend": legend, "last": str(zamanlar[-1]), "h0": 430,
            "trend": trend, "bbzemin": zemin_rgba, "toplam_h": 430 + sum(p["h"] for p in panes) + 30 + (62 if trend else 0)}
    return veri, son


def _yukari_gecis(seri: pd.Series, seviye: float, n: int) -> bool:
    s = seri.iloc[-(n + 1):]
    return bool(((s.shift(1) <= seviye) & (s > seviye)).iloc[1:].any())


def _asagi_gecis(seri: pd.Series, seviye: float, n: int) -> bool:
    s = seri.iloc[-(n + 1):]
    return bool(((s.shift(1) >= seviye) & (s < seviye)).iloc[1:].any())


def gunluk_sinyal(df: pd.DataFrame, esik=None, geri: int = 3, strict_mode: bool = False):
    """Günlük mumlardan AL / SAT / İZLE kararı. İlke: bant dibi veya tepesi TEK BAŞINA sinyal değildir;
    dönüş onayı (CCI eşiği geri geçer + kapanış yönü) gerekir.
    tetik: AL | SAT | IZLE | ASIRI_ALIM | TREND | YOK
    strict_mode=True oldugunda ek kuralalar uygulanir:
      1) Hard Trend: close >= EMA50 (asagi trendte AL yok)
      2) Hacim patlamasi: RVOL >= 1.5
      3) Momentum korusu: 45 <= RSI <= 70"""
    if df is None or len(df) < 60:
        return None
    esik = int(esik or cci_esik())
    c = df["Close"]
    _, _, _, pctb = bollinger(c)
    cc, rr = cci(df), rsi(c)
    ema12, ema50 = _ema(c, ema_n(False)), _ema(c, ema_n(True))
    pb, cs, rs = float(pctb.iloc[-1]), float(cc.iloc[-1]), float(rr.iloc[-1])
    if np.isnan(pb) or np.isnan(cs):
        return None
    yukselen, dusen = c.iloc[-1] > c.iloc[-2], c.iloc[-1] < c.iloc[-2]
    trend_yukari = bool(c.iloc[-1] > ema50.iloc[-1])
    guclu_trend = trend_yukari and bool(ema12.iloc[-1] > ema50.iloc[-1])
    temel = {"pctb": round(pb, 2), "cci": round(cs, 0), "rsi": round(rs, 1), "trend_yukari": trend_yukari}

    def cevap(tetik, etiket, aksiyon):
        return {**temel, "tetik": tetik, "etiket": etiket, "aksiyon": aksiyon}

    def strict_ok() -> bool:
        """Strict moddaki 3 ek filtreyi kontrol eder."""
        if c.iloc[-1] < ema50.iloc[-1]:
            return False
        rv = daily_rvol(df)
        if rv is None or rv < 1.5:
            return False
        if rs < 45 or rs > 70:
            return False
        return True

    if _yukari_gecis(cc, -esik, geri) and yukselen:
        if strict_mode and not strict_ok():
            return cevap("YOK", "⚪ Nötr / bekle", "Strict filtre: trend/hacim/RSI kosulu saglanmadi.")
        guven = "orta" if trend_yukari else "DÜŞÜK (trend aleyhine: küçük lot)"
        return cevap("AL", "🟢 AL: dip dönüşü",
                     f"CCI -{esik} üstüne döndü, kapanış yükseldi. Güven: {guven}. Stop: son 5 günün dibi.")
    if _asagi_gecis(cc, esik, geri) and dusen and pb > 0.5:
        return cevap("SAT", "🔴 SAT / KÂR AL: tepe dönüşü",
                     f"CCI +{esik} altına döndü, kapanış düştü. Elindeyse kâr al / stop'u sıkılaştır.")
    if guclu_trend and _yukari_gecis(cc, 0, geri) and pb < 0.8 and yukselen:
        if strict_mode and not strict_ok():
            return cevap("YOK", "⚪ Nötr / bekle", "Strict filtre: trend/hacim/RSI kosulu saglanmadi.")
        return cevap("AL", "🟢 AL: trend içi geri çekilme",
                     "Yükseliş trendinde CCI sıfırı yukarı geçti, üst banttan uzak. Stop: son 5 günün dibi.")
    if c.iloc[-2] >= ema50.iloc[-2] and c.iloc[-1] < ema50.iloc[-1] and cs < 0 and pb > 0.25:
        return cevap("SAT", f"🔴 ÇIK uyarısı: {ema_adi(True)} altına kapanış",
                     "Trend bozuldu ve fiyat bant dibinde değil. Elindeyse stop'a göre çık.")
    if cs < -esik and pb < 0.25:
        return cevap("IZLE", "🟡 DİPTE: dönüş bekle",
                     f"Aşırı satım. Yeni alma, elindeyse SATMA. CCI -{esik} üstüne çıkıp kapanış yükselince AL.")
    if pb <= 0.10:
        return cevap("IZLE", "🟡 Alt banda yakın (CCI teyidi yok)",
                     "Bant dibi tek başına sinyal değil; fiyat bandı yürüyebilir. Dönüş onayını bekle.")
    if cs > esik and pb > 0.75:
        return cevap("ASIRI_ALIM", "🟠 ÜST BANT: kovalama",
                     f"Yeni alma. Elindeyse stop'u yukarı çek; CCI +{esik} altına inerse SAT.")
    if guclu_trend:
        if pb >= 0.8:
            return cevap("TREND", "📈 Güçlü trend, üst banda yakın",
                         f"Ciddi AL sinyali yok. Geri çekilme (orta bant / {ema_adi(False)}) ve CCI sıfır dönüşü bekle.")
        return cevap("TREND", "📈 Yükseliş trendi", "Elindeyse tut. Yeni giriş için geri çekilme dönüşü bekle.")
    return cevap("YOK", "⚪ Nötr / bekle", "Net sinyal yok.")


def gunluk_backtest(df, esik=None, geri=3, maks_gun=15, maliyet=0.0005, strict_mode=False):
    """Dip dönüşü kuralının geçmişi: CCI -esik'i yukarı geçer + kapanış yükselir -> ertesi gün açılışta al.
    Stop: son 5 günün dibi. Hedef: Bollinger orta bandı. En çok maks_gun gün. Stop/hedef aynı gün olursa stop."""
    if df is None or len(df) < 80:
        return pd.DataFrame()
    esik = int(esik or cci_esik())
    orta, _, _, _ = bollinger(df["Close"])
    o, h, l, c = (df[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
    cc, mid, tarih, n = cci(df).to_numpy(), orta.to_numpy(), df.index, len(df)
    # Strict mode: pre-compute EMA50, RSI, RVOL arrays
    if strict_mode:
        c_ser = df["Close"]
        v_ser = df["Volume"]
        ema50_arr = _ema(c_ser, ema_n(True)).to_numpy()
        rsi_arr = rsi(c_ser).to_numpy()
        rvol_arr = np.full(n, np.nan)
        vol_np = v_ser.to_numpy()
        for ii in range(20, n):
            rvol_arr[ii] = vol_np[ii] / vol_np[ii - 20:ii].mean()
    sonuc, i = [], 60
    while i < n - 2:
        p = cc[i - geri:i + 1]
        if np.any((p[:-1] <= -esik) & (p[1:] > -esik)) and c[i] > c[i - 1]:
            # Strict mode: 3 filters
            if strict_mode:
                if c[i] < ema50_arr[i]:
                    i += 1
                    continue
                if np.isnan(rvol_arr[i]) or rvol_arr[i] < 1.5:
                    i += 1
                    continue
                if np.isnan(rsi_arr[i]) or rsi_arr[i] < 45 or rsi_arr[i] > 70:
                    i += 1
                    continue
            giris, stop = o[i + 1], l[max(0, i - 4):i + 1].min()
            risk = giris - stop
            if risk > 0 and risk / giris > 0.003:
                son_j = min(i + 1 + maks_gun, n - 1)
                cikis, sebep, j_bitis = c[son_j], "süre", son_j
                for j in range(i + 1, son_j + 1):
                    if o[j] <= stop:
                        cikis, sebep, j_bitis = o[j], "stop", j
                        break
                    if l[j] <= stop:
                        cikis, sebep, j_bitis = stop, "stop", j
                        break
                    if mid[j - 1] > giris and h[j] >= mid[j - 1]:
                        cikis, sebep, j_bitis = max(mid[j - 1], o[j]), "orta bant", j
                        break
                net = cikis - giris - maliyet * (giris + cikis)
                sonuc.append({"Tarih": tarih[i + 1].date(), "Giriş": round(giris, 2), "Stop": round(stop, 2),
                              "Çıkış": round(cikis, 2), "Sebep": sebep, "Gün": j_bitis - i,
                              "R": round(net / risk, 3)})
                i = j_bitis
        i += 1
    return pd.DataFrame(sonuc)


def gunluk_simulasyon(df, giris, stop, hedef, n_sim=10000, gun=15, maliyet=0.0005, trend_sifirla=True, seed=7):
    """Günlük mumlarla 'bu işlem bugün açılsaydı' simülasyonu (aday taraması için).
    Hissenin geçmiş günlük hareketlerinden (kapanış, yüksek, alçak; hepsi bir önceki kapanışa göre) rastgele çekerek
    n_sim yolu en çok `gun` gün oynatır. Stop/hedef gün içi yüksek/alçak ile kontrol edilir; aynı gün ikisi de görülürse
    stop sayılır (kötümser). trend_sifirla=True: geçmişin ortalama yükseliş/düşüş eğilimi çıkarılır ('son iki yıl
    yükseldi, yine yükselir' denmesin). Süre dolunca açık kalan yol, o günkü kapanışla R cinsinden hesaba katılır.
    Döner: {hedef_yuzde, stop_yuzde, acik_yuzde, beklenen_r, ornek} ya da None (veri az / stop-hedef geçersiz).
    Sınırlar: geçmiş günleri karıştırır (volatilite kümelenmesi, haber ve piyasa şoku yok); ±%20 üstü günler
    (bölünme/bedelsiz düzeltme hatası şüphesi) havuza alınmaz; gün başı boşluğu (gap) stop'u atlayabilir, burada
    stop seviyesinde çıkılmış sayılır (hafif iyimser)."""
    if df is None or len(df) < 120 or not (stop < giris < hedef):
        return None
    onceki = df["Close"].shift(1)
    havuz = pd.concat([df["Close"] / onceki - 1, df["High"] / onceki - 1, df["Low"] / onceki - 1], axis=1).dropna().to_numpy()
    havuz = havuz[np.abs(havuz[:, 0]) <= 0.20]
    if len(havuz) < 100:
        return None
    rng = np.random.default_rng(seed)
    kayma = float(havuz[:, 0].mean()) if trend_sifirla else 0.0
    fiyat = np.full(n_sim, float(giris))
    canli = np.ones(n_sim, dtype=bool)
    hedef_say = stop_say = 0
    for _ in range(int(gun)):
        sec = havuz[rng.integers(0, len(havuz), n_sim)] - kayma
        c = sec[:, 0]
        hi, lo = np.maximum(sec[:, 1], c), np.minimum(sec[:, 2], c)
        yuksek, dusuk = fiyat * (1 + hi), fiyat * (1 + lo)
        stop_mu = canli & (dusuk <= stop)
        hedef_mu = canli & (yuksek >= hedef) & ~stop_mu
        stop_say += int(stop_mu.sum())
        hedef_say += int(hedef_mu.sum())
        canli &= ~(stop_mu | hedef_mu)
        fiyat = fiyat * (1 + c)
    acik = int(canli.sum())
    risk = giris - stop
    acik_r = float(((fiyat[canli] - giris) / risk).sum()) if acik else 0.0
    r_hedef = (hedef - giris) / risk
    maliyet_r = maliyet * 2 * giris / risk
    beklenen = (hedef_say * r_hedef - stop_say + acik_r) / n_sim - maliyet_r
    return {"hedef_yuzde": round(hedef_say / n_sim * 100, 1), "stop_yuzde": round(stop_say / n_sim * 100, 1),
            "acik_yuzde": round(acik / n_sim * 100, 1), "beklenen_r": round(beklenen, 3), "ornek": len(havuz)}


# ============================================================ piyasa nabzı, veri kalitesi, temel
def piyasa_nabzi(df):
    """BIST 100 günlük verisinden risk rejimi. Oynaklık: son 10 günün RMS getirisi / son 1 yılın medyanı."""
    if df is None or len(df) < 60:
        return None
    c = df["Close"]
    getiri = np.log(c).diff()
    roll = (getiri ** 2).rolling(10).mean() ** 0.5          # RMS: sürekli düşüş günlerini de yakalar
    oran = float(roll.iloc[-1] / roll.tail(250).median())
    g1 = float(c.pct_change().iloc[-1] * 100)
    g5 = float((c.iloc[-1] / c.iloc[-6] - 1) * 100)
    ema50 = float(_ema(c, ema_n(True)).iloc[-1])
    dusen = int((c.diff().tail(5) < 0).sum())
    if oran >= 1.6:
        rejim, carpan = "çok yüksek oynaklık", 0.5
    elif oran >= 1.15:
        rejim, carpan = "yüksek oynaklık", 0.75
    else:
        rejim, carpan = "normal", 1.0
    zayif = bool((c.iloc[-1] < ema50 and g5 < 0) or g5 <= -4)
    if zayif:
        carpan = min(carpan, 0.75)
    return {"kapanis": float(c.iloc[-1]), "gun": round(g1, 2), "bes_gun": round(g5, 2),
            "oynaklik_orani": round(oran, 2), "rejim": rejim, "ema50_alti": bool(c.iloc[-1] < ema50),
            "dusen_gun": dusen, "carpan": carpan, "tarih": df.index[-1].strftime("%d.%m.%Y"), "zayif": zayif}


def veri_kalitesi(df, simdi):
    """5 dk veri için basit sağlık kontrolleri. simdi: Türkiye saati, tz'siz datetime."""
    uyar = []
    d = seans_filtrele(df)
    if d.empty:
        return ["Seans saatlerinde veri yok."]
    son = d.index[-1].tz_localize(None)
    seans_acik = simdi.weekday() < 5 and "10:20" <= simdi.strftime("%H:%M") <= "17:55"
    if seans_acik:
        dk = (simdi - son).total_seconds() / 60
        if son.date() != simdi.date():
            uyar.append("Bugüne ait veri yok: ekrandaki her şey önceki seansa aittir.")
        elif dk > 35:
            uyar.append(f"Veri {dk:.0f} dk gecikmeli (Yahoo için ~15 dk normaldir). Canlı fiyatı aracı kurumdan girin.")
    g = d[d.index.date == d.index[-1].date()]
    beklenen = int(((g.index[-1].hour * 60 + g.index[-1].minute) - 600) // 5) + 1
    if beklenen >= 12 and len(g) < 0.9 * beklenen:
        uyar.append(f"Son günde eksik mum var ({len(g)}/{beklenen}): göstergeler ve ORB aralığı hatalı olabilir.")
    if len(g) and (g["Volume"] == 0).mean() > 0.10:
        uyar.append("Son günde hacmi sıfır olan mum oranı yüksek: hacim (RVOL) güvenilmez.")
    ret = d["Close"].groupby(d.index.date).pct_change().abs()
    if ret.max() > 0.08:
        uyar.append(f"Verideki bir 5 dk mumda %{ret.max() * 100:.0f} sıçrama var: bölünme/veri hatası olabilir.")
    return uyar


def temel_ozet(info: dict):
    """Yahoo'nun temel verilerinden bilgi amaçlı tablo + dikkat bayrakları. BIST için eksik/hatalı olabilir;
    TMS 29 oranları bozar, bu yüzden hiçbir bayrak sinyali engellemez."""
    if not info:
        return [], []

    def g(k):
        v = info.get(k)
        return v if isinstance(v, (int, float)) and not (isinstance(v, float) and np.isnan(v)) else None

    satirlar, bayrak = [], []
    sektor = str(info.get("sector") or "")
    if "Financial" in sektor:
        bayrak.append("Banka/finans: klasik sanayi rasyoları uygun değil; net faiz marjı, kredi kalitesi, sermaye yeterliliğine bakın.")
    fk, pddd, roe = g("trailingPE"), g("priceToBook"), g("returnOnEquity")
    fdfavok, cari = g("enterpriseToEbitda"), g("currentRatio")
    ocf, fcf = g("operatingCashflow"), g("freeCashflow")
    borc, nakit, favok = g("totalDebt"), g("totalCash"), g("ebitda")
    netborc_favok = (borc - nakit) / favok if (borc is not None and nakit is not None and favok and favok > 0) else None

    def f(v, k=2, yuzde=False):
        return "yok" if v is None else (f"%{v * 100:.1f}" if yuzde else f"{v:,.{k}f}")
    satirlar += [("F/K", f(fk)), ("PD/DD", f(pddd)), ("FD/FAVÖK", f(fdfavok)), ("ROE", f(roe, yuzde=True)),
                 ("Net borç / FAVÖK", f(netborc_favok)), ("Cari oran", f(cari)),
                 ("İşletme nakit akışı", f(ocf, 0)), ("Serbest nakit akışı (işletme - CAPEX)", f(fcf, 0))]
    if ocf is not None and ocf <= 0:
        bayrak.append("İşletme faaliyetlerinden nakit akışı negatif: kâr kalitesini sorgulayın.")
    if fcf is not None and fcf < 0:
        bayrak.append("Serbest nakit akışı negatif: borç ödeme/temettü/büyüme kendi kaynaklarıyla finanse edilemiyor olabilir.")
    if netborc_favok is not None and netborc_favok > 3:
        bayrak.append("Net borç/FAVÖK 3'ün üstünde (genel kabul; sektöre göre değişir): yüksek faiz ortamında kaldıraç riski.")
    if favok is not None and favok <= 0:
        bayrak.append("FAVÖK ≤ 0: TMS 29 etkisi olabilir, KAP'taki TMS 29 öncesi/sonrası tabloları karşılaştırın.")
    if cari is not None and cari < 1:
        bayrak.append("Cari oran 1'in altında: kısa vadeli borçlar dönen varlıklardan fazla.")
    return satirlar, bayrak




# ============================================================ İş Yatırım günlük tarihsel fiyat
ISY_URL = "https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/Data.aspx/HisseTekil"
ISY_SAYFA = "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/Tarihsel-Fiyat-Bilgileri.aspx"


def _isy_tarih(x):
    m = re.search(r"/Date\((-?\d+)", str(x))
    if m:
        return pd.Timestamp(int(m.group(1)), unit="ms").normalize()
    t = str(x).strip()
    if re.match(r"^\d{1,2}[-./]\d{1,2}[-./]\d{4}", t):          # GG-AA-YYYY (Türkiye biçimi): gün önce
        return pd.to_datetime(t[:10].replace("/", "-").replace(".", "-"), format="%d-%m-%Y", errors="coerce")
    return pd.to_datetime(t, errors="coerce")                     # ISO (YYYY-AA-GG) ve diğerleri


def isy_gunluk(kod: str, baslangic: str = "01-01-1995", bitis=None, zaman_asimi: int = 25, acici=None):
    """İş Yatırım 'Tarihsel Fiyat Bilgileri' sayfasının arka plandaki veri adresinden günlük veri çeker (Matriks kaynaklı).
    Adres sayfanın kendi çağrısıdır, resmi/garantili bir API DEĞİLDİR: değişirse hata verir (uygulama Yahoo'ya döner).
    Sayfa AÇILIŞ fiyatı vermez: Open = önceki kapanış kabul edilir (analizde 'ertesi gün açılış' = sinyal günü kapanışı olur).
    Döner: (df, bilgi). Hata: (None, hata metni). df sütunları: Open, High, Low, Close, Volume (+ Endeks: o günkü BIST 100, varsa).
    acici: test için urlopen yerine geçecek fonksiyon."""
    kod = kod.replace(".IS", "").upper()
    if kod in EMTIA:
        return None, "BIST dışı enstrüman (İş Yatırım verisi yok)"
    bitis = bitis or pd.Timestamp.now().strftime("%d-%m-%Y")
    adres = ISY_URL + "?" + urllib.parse.urlencode({"hisse": kod, "startdate": baslangic, "enddate": bitis})
    istek = urllib.request.Request(adres, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
        "Accept": "application/json, text/plain, */*", "Referer": ISY_SAYFA})
    try:
        with (acici or urllib.request.urlopen)(istek, timeout=zaman_asimi) as r:
            ham = r.read().decode("utf-8", errors="replace")
        j = json.loads(ham)
    except Exception as e:
        return None, f"bağlantı/okuma hatası: {type(e).__name__}: {str(e)[:150]}"
    satirlar = j if isinstance(j, list) else (j.get("value") or j.get("d") or j.get("Value") or [])
    if isinstance(satirlar, dict):
        satirlar = satirlar.get("value") or satirlar.get("Value") or []
    if not satirlar:
        return None, f"veri boş döndü (yanıtın anahtarları: {list(j)[:6] if isinstance(j, dict) else 'liste'})"
    t = pd.DataFrame(satirlar)
    sutun = {c.upper(): c for c in t.columns}

    def bul(*adaylar):
        for a in adaylar:
            if a in sutun:
                return t[sutun[a]]
        return None

    tarih, kapanis = bul("HGDG_TARIH", "TARIH"), bul("HGDG_KAPANIS", "KAPANIS")
    if tarih is None or kapanis is None:
        return None, f"beklenen sütunlar yok (gelen sütunlar: {list(t.columns)[:10]})"
    d = pd.DataFrame({"Close": pd.to_numeric(kapanis, errors="coerce")})
    d.index = pd.DatetimeIndex([_isy_tarih(x) for x in tarih])
    for ad, adaylar in (("Low", ("HGDG_MIN", "MIN")), ("High", ("HGDG_MAX", "MAX")), ("Volume", ("HGDG_HACIM", "HACIM")),
                        ("Endeks", ("END_ENDEKS", "BIST100"))):
        v = bul(*adaylar)
        if v is not None:
            d[ad] = pd.to_numeric(v, errors="coerce").to_numpy()
    d = d[d.index.notna() & d["Close"].notna() & (d["Close"] > 0)].sort_index()
    d = d[~d.index.duplicated(keep="last")]
    if len(d) < 100:
        return None, f"yetersiz veri ({len(d)} gün)"
    for ad in ("High", "Low"):                                   # 0 veya eksik gün içi değer -> kapanış
        d[ad] = d[ad].where(d[ad] > 0, d["Close"]) if ad in d else d["Close"]
    d["High"], d["Low"] = d[["High", "Close"]].max(axis=1), d[["Low", "Close"]].min(axis=1)
    d["Open"] = d["Close"].shift(1).fillna(d["Close"])
    if "Volume" not in d:
        d["Volume"] = 0.0
    cik = ["Open", "High", "Low", "Close", "Volume"] + (["Endeks"] if "Endeks" in d else [])
    d = d[cik]
    return d, f"İş Yatırım: {len(d)} gün, {d.index[0].date()} → {d.index[-1].date()} ({(len(d) / 250):.1f} yıl)"

# ============================================================ dip dönüşü, gösterge araştırması, mevsimsellik
DIP_RSI, DIP_CCI, FELAKET_PAYI = 35, -100, 0.03
AY_ADLARI = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def dip_serisi(df: pd.DataFrame) -> pd.Series:
    """Her gün için 'dipten dönüş' (üçü birden): son 2 günde Bollinger alt banda iğne + bant içinde kapanış,
    son 3 günde RSI <= 35 ve CCI <= -100. Kapanışa göre, geleceğe bakmaz."""
    c = df["Close"]
    _, _, alt, _ = bollinger(c)
    igne = (df["Low"] <= alt) & (c > alt)
    igne2 = igne | igne.shift(1, fill_value=False)
    rsi_dusuk = rsi(c).rolling(3).min() <= DIP_RSI
    cci_dusuk = cci(df).rolling(3).min() <= DIP_CCI
    return (igne2 & rsi_dusuk & cci_dusuk).fillna(False).astype(bool)


def dip_donus_var(df):
    """Son günde dipten dönüş var mı? Varsa iğne dibini (son 3 günün en düşüğü) verir."""
    if df is None or len(df) < 60:
        return None
    if not bool(dip_serisi(df).iloc[-1]):
        return {"var": False}
    c = df["Close"]
    return {"var": True, "igne_dibi": float(df["Low"].iloc[-3:].min()),
            "rsi_min": float(rsi(c).iloc[-3:].min()), "cci_min": float(cci(df).iloc[-3:].min())}


def _durum(n, t, ex, n_te, ex_te):
    if n >= 12 and t == t and t >= 2 and n_te >= 4 and ex_te == ex_te and ex_te > 0:
        return "uyuyor"
    if n >= 8 and ex <= 0:
        return "uymuyor"
    return "belirsiz"


def gosterge_arastir(df, maliyet=0.0005, bekleme=5, ana_ufuk=10):
    """Bir hissenin alınabilen tüm günlük geçmişinde dip-dönüşü kurallarını ayrı ayrı sınar.
    Olay: kapanışta kural tetiklenir -> ertesi gün açılıştan al -> 5/10/20 gün sonra kapanışta sat.
    'Fazla' = olay ortalaması - hissenin HER GÜN alınsaymış ortalaması (hissenin kendi yükselişini düşer).
    Eğitim/sınama: günlerin ilk %70'i / son %30'u. Döner: (tablo, özet) veya (None, None)."""
    if df is None or len(df) < 750:
        return None, None
    df = df[["Open", "High", "Low", "Close"]].dropna()
    n = len(df)
    o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    _, _, alt, _ = bollinger(df["Close"])
    cc, rr = cci(df).to_numpy(), rsi(df["Close"]).to_numpy()
    altv = alt.to_numpy()
    with np.errstate(invalid="ignore"):
        olaylar = {
            "bb": ("Bollinger alt bant iğne dönüşü", (l <= altv) & (c > altv)),
            "rsi": ("RSI 30 üstüne dönüş", (np.r_[np.nan, rr[:-1]] <= 30) & (rr > 30)),
            "cci100": ("CCI -100 üstüne dönüş", (np.r_[np.nan, cc[:-1]] <= -100) & (cc > -100)),
            "cci125": ("CCI -125 üstüne dönüş", (np.r_[np.nan, cc[:-1]] <= -125) & (cc > -125)),
            "birlesim": ("Üçü birden (iğne + RSI≤35 + CCI≤-100)", dip_serisi(df).to_numpy()),
        }
    # bölünme/bedelsiz hatası şüphesi: günlük sınır ±%10 olduğundan %20 üstü sıçrama veri hatasıdır
    sicra = np.flatnonzero(np.abs(np.diff(c) / c[:-1]) > 0.20) + 1
    kirli = np.zeros(n, bool)
    for j in sicra:
        kirli[max(0, j - 60):min(n, j + 22)] = True
    kesim = int(n * 0.7)
    ilk = 60
    maliyet2 = 2 * maliyet
    satirlar, durumlar, tler = [], {}, {}
    for anahtar, (ad, olay) in olaylar.items():
        idx, son = [], -10 ** 9
        for i in np.flatnonzero(np.nan_to_num(olay.astype(float)) > 0):
            if i < ilk or kirli[i] or i - son < bekleme:
                continue
            idx.append(i)
            son = i
        idx = np.array(idx, int)
        sonuc = {}
        for u in (5, 10, 20):
            tum = np.arange(ilk, n - 1 - u)
            tum = tum[~kirli[tum]]
            r_tum = c[tum + u] / o[tum + 1] - 1 - maliyet2
            ev = idx[idx + u <= n - 1]
            r_ev = c[ev + u] / o[ev + 1] - 1 - maliyet2 if len(ev) else np.array([])
            ev_te = r_ev[ev >= kesim] if len(ev) else np.array([])
            sonuc[u] = (r_tum, r_ev, tum, ev, ev_te)
        r_tum, r_ev, tum, ev, ev_te = sonuc[ana_ufuk]
        nn = len(r_ev)
        taban_ort = float(r_tum.mean()) if len(r_tum) else np.nan
        fazla = float(r_ev.mean() - taban_ort) if nn else np.nan
        se = float(r_ev.std(ddof=1) / np.sqrt(nn)) if nn > 1 else np.nan
        t = fazla / se if se and se == se and se > 0 else np.nan
        taban_te = float(r_tum[tum >= kesim].mean()) if (tum >= kesim).any() else np.nan
        fazla_te = float(ev_te.mean() - taban_te) if len(ev_te) else np.nan
        dd = float(np.mean([l[i + 1:i + ana_ufuk + 1].min() / o[i + 1] - 1 for i in ev])) if nn else np.nan
        durum = _durum(nn, t, fazla, len(ev_te), fazla_te)
        durumlar[anahtar], tler[anahtar] = durum, t
        satirlar.append({
            "Kural": ad, "İşlem": nn,
            "5g ort %": round(float(sonuc[5][1].mean()) * 100, 2) if len(sonuc[5][1]) else None,
            "10g ort %": round(float(r_ev.mean()) * 100, 2) if nn else None,
            "20g ort %": round(float(sonuc[20][1].mean()) * 100, 2) if len(sonuc[20][1]) else None,
            "10g fazla %": round(fazla * 100, 2) if nn else None,
            "İsabet %": round(float((r_ev > 0).mean()) * 100) if nn else None,
            "Genel isabet %": round(float((r_tum > 0).mean()) * 100) if len(r_tum) else None,
            "Ort. en kötü düşüş %": round(dd * 100, 1) if nn else None,
            "t": round(t, 2) if t == t else None,
            "Sınama işlem": len(ev_te),
            "Sınama fazla %": round(fazla_te * 100, 2) if fazla_te == fazla_te else None,
            "Sonuç": {"uyuyor": "✅ uyuyor", "uymuyor": "❌ uymuyor", "belirsiz": "❔ belirsiz"}[durum],
            "_anahtar": anahtar})
    iyiler = [k for k, d in durumlar.items() if d == "uyuyor" and k != "birlesim"]
    en_iyi = max(iyiler, key=lambda k: tler[k]) if iyiler else None
    oz = {"durum": durumlar, "en_iyi": en_iyi, "en_iyi_ad": olaylar[en_iyi][0] if en_iyi else None,
          "gun": n, "yil": round(n / 250, 1), "sicrama": int(len(sicra)), "kesim_tarih": str(df.index[kesim].date())}
    return pd.DataFrame(satirlar), oz


def _aylik_getiri(kapanis: pd.Series) -> pd.Series:
    c = kapanis.dropna()
    ay_son = c.groupby([c.index.year, c.index.month]).last()
    r = ay_son.pct_change().dropna()
    r.index.names = ["yil", "ay"]
    return r


def mevsimsellik(df, endeks=None, simdi=None):
    """Ay bazlı getiri (içinde bulunulan ay hariç). endeks verilirse (XU100) 'fazla getiri' de hesaplanır;
    enflasyon ve endeks yükselişi sonucu çarpıtmasın diye karar o fazlaya göre verilir.
    'güçlü' etiketi: >= 8 yıl, >= %70 yıl aynı yön, |t| >= 2, ilk ve son yarı aynı işaret.
    Döner: (tablo, bu_ay_kısmi_getiri veya None)."""
    if df is None or len(df) < 750:
        return None, None
    simdi = pd.Timestamp(simdi) if simdi is not None else pd.Timestamp.now()
    r = _aylik_getiri(df["Close"])
    yil_i, ay_i = r.index.get_level_values("yil"), r.index.get_level_values("ay")
    bu = (yil_i == simdi.year) & (ay_i == simdi.month)
    kismi = float(r[bu].iloc[0]) if bu.any() else None
    r = r[~bu]
    fz = None
    if endeks is not None and len(endeks) > 60:
        fz = (r - _aylik_getiri(endeks["Close"]).reindex(r.index)).dropna()
    satirlar = []
    for ay in range(1, 13):
        x = r.xs(ay, level="ay")
        if len(x) < 3:
            continue
        b = fz.xs(ay, level="ay") if fz is not None and ay in fz.index.get_level_values("ay") else x
        nb = len(b)
        std = b.std(ddof=1)
        t = float(b.mean() / (std / np.sqrt(nb))) if nb > 1 and std > 0 else np.nan
        oran = float((b > 0).mean())
        yari1, yari2 = b.iloc[:nb // 2].mean(), b.iloc[nb // 2:].mean()
        if nb >= 8 and t == t and oran >= 0.7 and t >= 2 and yari1 > 0 and yari2 > 0:
            sonuc = "✅ güçlü yükseliş mevsimi"
        elif nb >= 8 and t == t and oran <= 0.3 and t <= -2 and yari1 < 0 and yari2 < 0:
            sonuc = "🔻 güçlü zayıf mevsim"
        elif oran >= 0.7:
            sonuc = "↗ eğilim var, kanıt zayıf"
        elif oran <= 0.3:
            sonuc = "↘ eğilim var, kanıt zayıf"
        else:
            sonuc = "—"
        satirlar.append({"Ay": AY_ADLARI[ay - 1], "ay_no": ay, "Yıl": len(x),
                         "Ort. getiri %": round(float(x.mean()) * 100, 1),
                         "Medyan %": round(float(x.median()) * 100, 1),
                         "Yükselen yıl %": round(float((x > 0).mean()) * 100),
                         "Endekse göre fazla %": round(float(b.mean()) * 100, 1) if fz is not None else None,
                         "Endeksi geçen yıl %": round(oran * 100) if fz is not None else None,
                         "t": round(t, 2) if t == t else None, "Sonuç": sonuc})
    return pd.DataFrame(satirlar), kismi


# ============================================================ portföy
def portfoy_hesapla(islemler):
    """Ağırlıklı ortalama maliyet yöntemi. islemler: [{'id','tarih','kod','yon','lot','fiyat','komisyon'}], komisyon tek yön oran.
    Alış komisyonu maliyete eklenir; satış komisyonu satış tutarından düşülür. Açığa satış yoktur: eldekinden fazla satış hata sayılır.
    Döner: (pozisyonlar, kapanan, hatalar). pozisyonlar[kod] = {lot, maliyet (toplam), gerceklesen, komisyon}."""
    sirali = sorted(islemler, key=lambda x: (str(x["tarih"]), int(x["id"])))
    poz, kapanan, hata = {}, [], []
    for t in sirali:
        kod, lot = t["kod"], int(t["lot"])
        fiyat, kom = float(t["fiyat"]), float(t.get("komisyon", 0.0))
        p = poz.setdefault(kod, {"lot": 0, "maliyet": 0.0, "gerceklesen": 0.0, "komisyon": 0.0})
        if t["yon"] == "AL":
            tutar = lot * fiyat
            k = tutar * kom
            p["lot"] += lot
            p["maliyet"] += tutar + k
            p["komisyon"] += k
        else:
            if lot > p["lot"]:
                hata.append(f"{t['tarih']} {kod}: {lot} lot satış var ama o tarihte elde {p['lot']} lot var (işlem #{t['id']}).")
                continue
            ort = p["maliyet"] / p["lot"]
            tutar = lot * fiyat
            k = tutar * kom
            kz = tutar - k - lot * ort
            p["gerceklesen"] += kz
            p["komisyon"] += k
            p["lot"] -= lot
            p["maliyet"] -= lot * ort
            if p["lot"] == 0:
                p["maliyet"] = 0.0
            kapanan.append({"İşlem ID": t["id"], "Tarih": t["tarih"], "Hisse": kod, "Lot": lot, "Ort. maliyet": round(ort, 4),
                            "Satış": round(fiyat, 2), "Tutar (TL)": round(tutar - k, 2), "K/Z (TL)": round(kz, 2),
                            "K/Z (%)": round(kz / (lot * ort) * 100, 2)})
    return poz, kapanan, hata


def _swing_noktalar(seri, k=5, tepe=True):
    """k mum solunda ve sağında en yüksek (tepe) / en düşük (dip) olan noktaların değerleri (zaman sırasıyla)."""
    v = seri.to_numpy(float)
    out = []
    for i in range(k, len(v) - k):
        pencere = v[i - k:i + k + 1]
        if (tepe and v[i] == pencere.max()) or (not tepe and v[i] == pencere.min()):
            out.append(float(v[i]))
    return out


def dusus_kanitlari(df, fiyat, endeks=None):
    """Orta/uzun vade düşüş trendi kanıtları (günlük + haftalık). Döner: (tutanlar [metin], ölçülebilen kriter sayısı).
    Kriterler: günlük 50 ve 100 SMA altında 3 kapanış; alçalan tepe+dip; günlük RSI<50 (5 gün); Death Cross (son 20 gün);
    haftalık kapanış < 50 haftalık SMA; haftalık RSI<50; 20h SMA, 50h SMA'yı aşağı kesmiş (son 8 hafta);
    dağıtım (düşen haftada ortalamanın 1,5 katı hacim); endekse göre zayıflık (60 gün). Veri yetmeyen kriter sayılmaz. (v1.27)"""
    tut, olc = [], 0
    c = df["Close"].astype(float).copy()
    c.iloc[-1] = fiyat
    if len(c) >= 100:
        olc += 1
        s50, s100 = c.rolling(50).mean(), c.rolling(100).mean()
        if all(c.iloc[-i] < s50.iloc[-i] and c.iloc[-i] < s100.iloc[-i] for i in (1, 2, 3)):
            tut.append("son 3 kapanış 50 ve 100 günlük ortalamaların altında")
    if len(c) >= 80:
        olc += 1
        h, l = df["High"].astype(float).iloc[-120:], df["Low"].astype(float).iloc[-120:]
        th, dp = _swing_noktalar(h, 5, True), _swing_noktalar(l, 5, False)
        if len(th) >= 2 and len(dp) >= 2 and th[-1] < th[-2] and dp[-1] < dp[-2]:
            tut.append("günlükte alçalan tepe ve alçalan dip")
    if len(c) >= 30:
        olc += 1
        r = rsi(c)
        if len(r.dropna()) >= 5 and bool((r.iloc[-5:] < 50).all()):
            tut.append(f"günlük RSI son 5 gündür 50 altında ({float(r.iloc[-1]):.0f})")
    if len(c) >= 250:
        olc += 1
        s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
        fark = (s50 - s200).iloc[-21:]
        if fark.iloc[-1] < 0 and bool((fark > 0).any()):
            tut.append("50 günlük ortalama 200 günlüğü son 20 günde aşağı kesti (Death Cross)")
    try:
        w = df.resample("W").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()
        w.iloc[-1, w.columns.get_loc("Close")] = fiyat
    except Exception:
        w = None
    if w is not None:
        wc = w["Close"].astype(float)
        if len(wc) >= 50:
            olc += 1
            if wc.iloc[-1] < wc.rolling(50).mean().iloc[-1]:
                tut.append("haftalık kapanış 50 haftalık ortalamanın altında")
        if len(wc) >= 20:
            olc += 1
            rw = rsi(wc)
            if rw.notna().any() and float(rw.iloc[-1]) < 50:
                tut.append(f"haftalık RSI 50 altında ({float(rw.iloc[-1]):.0f})")
        if len(wc) >= 58:
            olc += 1
            fw = (wc.rolling(20).mean() - wc.rolling(50).mean()).iloc[-9:]
            if fw.iloc[-1] < 0 and bool((fw > 0).any()):
                tut.append("20 haftalık ortalama 50 haftalığı son 8 haftada aşağı kesti")
        if len(w) >= 24:
            olc += 1
            vort = float(w["Volume"].iloc[-24:-4].mean())
            dus = (w["Close"] < w["Open"]) & (w["Close"] < w["Close"].shift(1))
            if vort > 0 and bool(((w["Volume"] > 1.5 * vort) & dus).iloc[-4:].any()):
                tut.append("son 4 haftada düşerken ortalamanın 1,5 katı hacim (dağıtım)")
    if endeks is not None and len(endeks) > 61 and len(c) > 61:
        try:
            ec = endeks["Close"].astype(float)
            ec = ec[~ec.index.duplicated()]
            hh = float(c.iloc[-1] / c.iloc[-61] - 1) * 100
            ee = float(ec.iloc[-1] / ec.iloc[-61] - 1) * 100
            olc += 1
            if hh < 0 and hh < ee - 10:
                tut.append(f"60 günde endeksten zayıf (hisse %{hh:+.0f}, BIST 100 %{ee:+.0f})")
        except Exception:
            pass
    return tut, olc


UZUN_UZAMA = 35           # SMA50'nin yüzde kaç üstünde 'aşırı uzama' kâr al uyarısı (v1.32: 25 → 35)
UZUN_ATR_KAT = 4          # orta/uzun vade izleyen stop: son 22 günün zirvesi − UZUN_ATR_KAT × ATR(14) (v1.26)


def uzun_vade_karar(df, lot, ort, fiyat, kasa, tek_hisse_yuzde, max_kayip_tl,
                    stop_k=None, hedef_k=None, cikis_kom=0.0, gosterge=None, endeks=None):
    """Orta/uzun vade (haftalar-aylar) için pozisyon kararı (v1.26). Kısa vadeli kuraldan farkı: stop 'önceki 5 günün dibi' değil,
    **izleyen stop** = son 22 günün zirvesi − 4×ATR(14); trend ölçüsü 50 ve 200 günlük ortalama (SMA). Tek günlük SAT/aşırı alım
    sinyalleri çıkış nedeni sayılmaz (yükseliş trendinde yalnızca not düşülür). Karar kodları pozisyon_karari ile aynıdır.
    Öncelik: sizin stop'unuz > izleyen stop > hedef > SMA200 altı (2 kapanış) > SMA50 altı ve düşüyor > ağırlık > aşırı uzama > ilave > tut."""
    deger = lot * fiyat
    agirlik = deger / kasa * 100 if kasa > 0 else 0.0
    kz = (fiyat * (1 - cikis_kom) / ort - 1) * 100
    sonuc = {"agirlik": round(agirlik, 1), "kz_yuzde": round(kz, 2), "stop": None, "stop_kaynak": "",
             "onerilen_stop": None, "ilave_lot": 0, "azalt_lot": 0}
    if df is None or len(df) < 60:
        return {**sonuc, "karar": "VERI_YOK", "etiket": "⚪ Veri yok",
                "aciklama": "Günlük veri alınamadı veya yetersiz: karar üretilmedi. Kendi stop'unuza göre yönetin."}
    c = df["Close"].astype(float).copy()
    c.iloc[-1] = fiyat
    h, l = df["High"].astype(float), df["Low"].astype(float)
    atr = float(pd.Series(_tr(h.to_numpy(), l.to_numpy(), c.to_numpy())).iloc[-14:].mean())
    sma50 = float(c.iloc[-50:].mean())
    sma50_once = float(c.iloc[-55:-5].mean())
    sma200 = float(c.iloc[-200:].mean()) if len(c) >= 200 else None
    zirve = float(h.iloc[-22:].max())
    izleyen = zirve - UZUN_ATR_KAT * atr
    tepe52 = float(h.iloc[-252:].max())
    dip52 = float(l.iloc[-252:].min())
    stop, kaynak = (stop_k, "sizin stop'unuz") if stop_k else (izleyen, f"izleyen stop (22 gün zirvesi − {UZUN_ATR_KAT}×ATR)")
    oneri = round(izleyen, 2) if (izleyen < fiyat and (not stop_k or izleyen > stop_k * 1.005)) else None
    sonuc.update(stop=round(stop, 2), stop_kaynak=kaynak, onerilen_stop=oneri)
    yukari = fiyat > sma50 and (sma200 is None or sma50 > sma200)
    bilgi = (f"SMA50 {sma50:.2f}" + (f", SMA200 {sma200:.2f}" if sma200 else "") +
             f"; 52 hafta aralığı {dip52:.2f}-{tepe52:.2f}; fiyat SMA50'nin %{(fiyat / sma50 - 1) * 100:+.1f} yanında.")
    sonuc.update(sma50=round(sma50, 2), sma200=round(sma200, 2) if sma200 else None, atr=round(atr, 2),
                 uzun_trend="yukari" if yukari else "zayif")
    g = gunluk_sinyal(df) or {"tetik": "YOK", "etiket": ""}
    tetik = g["tetik"]
    try:
        kanit, kanit_n = dusus_kanitlari(df, fiyat, endeks)
    except Exception:
        kanit, kanit_n = [], 0
    sonuc.update(dusus_skor=len(kanit), dusus_olculen=kanit_n, dusus_kanit=kanit)
    sma20 = float(c.iloc[-20:].mean())
    toparlaniyor = bool(fiyat > sma20 and fiyat > float(c.iloc[-6]))       # v1.32: fiyat şu an yükseliyorsa gecikmeli kanıtla azaltma/çıkış yapılmaz
    kanit_metin = (f" Düşüş kanıtları ({len(kanit)}/{kanit_n}): " + "; ".join(kanit) + ".") if kanit else ""
    limit_tutar = kasa * tek_hisse_yuzde / 100

    def don(karar, etiket, aciklama, **ek):
        return {**sonuc, "karar": karar, "etiket": etiket, "aciklama": aciklama + " " + bilgi, **ek}

    if fiyat <= stop:
        if stop_k:
            return don("CIK", "🔴 ÇIK: sizin stop'unuz kırıldı",
                       f"Fiyat {fiyat:.2f}, stop'unuz {stop:.2f} altında. Kendi koyduğunuz kuralı uygulayın.")
        return don("CIK", "🔴 ÇIK: izleyen stop kırıldı (trend bozuldu)",
                   f"Fiyat {fiyat:.2f}, izleyen stop {stop:.2f} altına indi (son zirve {zirve:.2f}). Orta/uzun vadede bu, olağan geri "
                   f"çekilmeden büyük bir düşüş demektir: pozisyonu kapatmayı ya da en az yarısını satmayı değerlendirin.")
    if hedef_k and fiyat >= hedef_k:
        return don("KAR_AL", "🟢 HEDEF GELDİ: kâr al",
                   f"Fiyat hedefinize ({hedef_k:.2f}) ulaştı. Yarısını satıp kalanı izleyen stopla ({izleyen:.2f}) taşımak yaygın yöntemdir.")
    if sma200 is not None and len(c) >= 2 and c.iloc[-1] < sma200 and c.iloc[-2] < sma200 and fiyat < sma50 and not toparlaniyor:   # v1.33: SMA50 üstünde/toparlanan hissede çıkış yok
        return don("CIK", "🔴 ÇIK: SMA200 altında iki kapanış (uzun vade trend bozuldu)",
                   f"Üst üste iki kapanış 200 günlük ortalamanın ({sma200:.2f}) altında. Uzun vadeli yükseliş bozuldu.")
    if len(kanit) >= 5 and not toparlaniyor:
        return don("CIK", f"🔴 ÇIK: çoklu düşüş kanıtı ({len(kanit)}/{kanit_n})",
                   "Günlük ve haftalık göstergelerin çoğu aynı anda düşüş trendini gösteriyor." + kanit_metin)
    if len(kanit) >= 3 and not toparlaniyor:
        yari = int(np.ceil(lot / 2))
        return don("AZALT", f"🟠 DÜŞÜŞ KANITLARI ({len(kanit)}/{kanit_n}): yarısını azalt",
                   f"Yaklaşık {yari} lot azaltmak makul; kalanı için fiyat kırılan seviyeyi (50 günlük ortalama {sma50:.2f}) geri alamazsa "
                   f"ya da izleyen stop ({izleyen:.2f}) kırılırsa kapatın (retest başarısızsa)." + kanit_metin, azalt_lot=yari)
    if fiyat < sma50 and sma50 < sma50_once:
        yari = int(np.ceil(lot / 2))
        return don("AZALT", "🟠 TREND ZAYIFLADI: yarısını azalt",
                   f"Fiyat 50 günlük ortalamanın altında ve ortalama düşüyor. Yaklaşık {yari} lot azaltıp kalanı izleyen stopla "
                   f"({izleyen:.2f}) taşımak makul. İlave yapmayın.", azalt_lot=yari)
    if agirlik > tek_hisse_yuzde:
        fazla = int(np.ceil((deger - limit_tutar) / fiyat))
        return don("AZALT", "⚖️ AĞIRLIK LİMİTİ AŞILDI: azalt",
                   f"Pozisyon kasanın %{agirlik:.0f}'i; sınırınız %{tek_hisse_yuzde:g}. Yaklaşık {fazla} lot azaltmak sınırın içine döndürür.",
                   azalt_lot=fazla)
    uzama = (fiyat / sma50 - 1) * 100
    if kz > 0 and uzama >= UZUN_UZAMA:
        return don("KAR_AL", "🟠 AŞIRI UZAMA: kısmen kâr al",
                   f"Fiyat 50 günlük ortalamanın %{uzama:.0f} üstünde (aşırı uzamış). Trend bozulmadı; kısmen kâr alıp kalanı izleyen "
                   f"stopla ({izleyen:.2f}) taşımak yaygın yöntemdir.")
    if yukari and abs(uzama) <= 4 and kz > -5 and len(kanit) < 2:
        risk_lot = fiyat - izleyen
        risk_izin = int(max_kayip_tl // risk_lot) - lot if risk_lot > 0 else 0
        agirlik_izin = int((limit_tutar - deger) // fiyat)
        ilave = max(0, min(risk_izin, agirlik_izin))
        if ilave > 0:
            return don("ILAVE", "➕ İLAVE düşünülebilir: yükseliş trendinde SMA50'ye geri çekilme",
                       f"Uzun vade trend yukarı, fiyat 50 günlük ortalamaya yakın. Risk ve ağırlık sınırlarına göre en çok {ilave} lot "
                       f"(izleyen stop {izleyen:.2f}). Küçük başlayın.", ilave_lot=ilave)
    not_ = ""
    if sma200 is not None and fiyat < sma200:
        not_ += f" (Fiyat SMA200'ün ({sma200:.2f}) altında: uzun vade yükseliş henüz teyit edilmedi, ilave yapmayın. Fiyat SMA50'nin altına inerse çıkış uyarısı gelir.)"
    if toparlaniyor and len(kanit) >= 3:
        not_ += " (Düşüş kanıtları gecikmeli göstergelerden geliyor; fiyat 20 günlük ortalamanın üstünde ve yükseliyor: azaltma ertelendi, izleyen stopu izleyin.)"
    if tetik in ("SAT", "ASIRI_ALIM"):
        not_ = f" (Kısa vade uyarısı var: «{g['etiket']}»; orta/uzun vadede tek başına çıkış nedeni değil, izleyen stopu yukarı çekin.)"
    if yukari:
        return don("TUT", "📈 TUT: uzun vade trend yukarı",
                   f"Fiyat 50 ve 200 günlük ortalamaların üstünde; çıkış nedeni yok (%{kz:.1f}). İzleyen stop {izleyen:.2f}.{not_}{kanit_metin}")
    return don("TUT", "⚪ TUT: trend belirsiz",
               f"Net bir uzun vade çıkış ya da ilave sinyali yok (%{kz:.1f}). İzleyen stop {izleyen:.2f}.{not_}{kanit_metin}")


def pozisyon_karari(df, lot, ort, fiyat, kasa, tek_hisse_yuzde, max_kayip_tl,
                    stop_k=None, hedef_k=None, cikis_kom=0.0, gosterge=None, ufuk="kisa", endeks=None):
    """Eldeki bir pozisyon için kural tabanlı uyarı. df: günlük OHLC. Öncelik sırası:
    stop kırıldı > hedef geldi > günlük SAT sinyali > ağırlık limiti aşıldı > üst bant > AL sinyali (ilave) > dip > tut.
    karar: CIK | BEKLE | KAR_AL | AZALT | ILAVE | TUT | VERI_YOK. Yatırım tavsiyesi değildir.
    Teknik stop (sizin stop'unuz değil) kırılmış ama fiyat Bollinger alt banda iğne atıp dönmüş, RSI ve CCI aşırı satımdaysa
    hemen 'ÇIK' denmez: BEKLE (dönüş teyidi). Felaket stopu (iğne dibi -%3) kırılırsa, ikinci ardışık kapanış stop altında
    kalırsa veya bu hissede dip-dönüşü kuralı geçmişte tutmamışsa (gosterge['dip_durum']=='uymuyor') yine ÇIK."""
    if ufuk == "orta_uzun":
        return uzun_vade_karar(df, lot, ort, fiyat, kasa, tek_hisse_yuzde, max_kayip_tl, stop_k, hedef_k, cikis_kom, gosterge, endeks)
    deger = lot * fiyat
    agirlik = deger / kasa * 100 if kasa > 0 else 0.0
    kz = (fiyat * (1 - cikis_kom) / ort - 1) * 100
    sonuc = {"agirlik": round(agirlik, 1), "kz_yuzde": round(kz, 2), "stop": None, "stop_kaynak": "",
             "onerilen_stop": None, "ilave_lot": 0, "azalt_lot": 0}
    if df is None or len(df) < 60:
        return {**sonuc, "karar": "VERI_YOK", "etiket": "⚪ Veri yok",
                "aciklama": "Günlük veri alınamadı veya yetersiz: karar üretilmedi. Kendi stop'unuza göre yönetin."}
    g = gunluk_sinyal(df) or {"tetik": "YOK", "trend_yukari": False, "etiket": ""}
    teknik_stop = float(df["Low"].iloc[-6:-1].min())          # önceki 5 günün dibi (bugünkü mum hariç)
    stop, kaynak = (stop_k, "sizin stop'unuz") if stop_k else (teknik_stop, "önceki 5 günün dibi")
    oneri = None
    adaylar = []
    if teknik_stop > stop * 1.005:
        adaylar.append(teknik_stop)
    if kz >= 5 and stop < ort:
        adaylar.append(ort)                                    # %5 üstü kârda stop'u maliyete çek
    adaylar = [a for a in adaylar if a < fiyat]
    if adaylar:
        oneri = round(max(adaylar), 2)
    sonuc.update(stop=round(stop, 2), stop_kaynak=kaynak, onerilen_stop=oneri)
    tetik, trend = g["tetik"], bool(g.get("trend_yukari"))
    limit_tutar = kasa * tek_hisse_yuzde / 100

    def don(karar, etiket, aciklama, **ek):
        return {**sonuc, "karar": karar, "etiket": etiket, "aciklama": aciklama, **ek}

    if fiyat <= stop:
        dip = dip_donus_var(df) if not stop_k else None          # sizin stop'unuza dokunulmaz
        if dip and dip.get("var"):
            felaket = dip["igne_dibi"] * (1 - FELAKET_PAYI)
            kapanislar = df["Close"].to_numpy(float).copy()
            kapanislar[-1] = fiyat
            alti = 0
            for x_ in kapanislar[::-1]:
                if x_ < stop:
                    alti += 1
                else:
                    break
            dip_durum = (gosterge or {}).get("dip_durum")
            bilgi = (f"RSI {dip['rsi_min']:.0f}, CCI {dip['cci_min']:.0f}, alt banda iğne atıp bant içine dönmüş. ")
            if dip_durum == "uymuyor":
                return don("CIK", "🔴 TAMAMEN ÇIK: stop kırıldı (bu hissede dip dönüşü geçmişte tutmamış)",
                           f"Fiyat {fiyat:.2f}, stop ({kaynak}) {stop:.2f} altında. {bilgi}Ama uzun geçmiş sınamasında bu hissede "
                           f"dip-dönüşü kuralı beklenenden iyi çıkmadı; bekleme gerekçesi yok.")
            if fiyat <= felaket:
                return don("CIK", "🔴 TAMAMEN ÇIK: felaket stopu kırıldı",
                           f"Fiyat {fiyat:.2f}, iğne dibinin %{FELAKET_PAYI * 100:g} altına ({felaket:.2f}) indi. Dönüş beklentisi bozuldu.")
            if alti >= 2:
                return don("CIK", "🔴 TAMAMEN ÇIK: dönüş teyidi gelmedi",
                           f"Üst üste {alti} kapanış stop ({stop:.2f}) altında. {bilgi}Dönüş gelmedi; bekleme süresi doldu.")
            ek = " Bu hissede dip-dönüşü kuralı uzun geçmiş sınamasında işe yaramış (✅)." if dip_durum == "uyuyor" else \
                " Bu hissede dip-dönüşü kuralının geçmişi belirsiz: bekleme kısa tutuldu."
            return don("BEKLE", "🟠 STOP KIRILDI ama DİPTE: dönüş teyidi bekle",
                       f"Fiyat {fiyat:.2f}, stop ({kaynak}) {stop:.2f} altında. {bilgi}Bu bir dönüş olabilir.{ek} "
                       f"Teyit: bir sonraki günlük kapanış {stop:.2f} üstünde olursa tut. Çıkış koşulları: kapanış yine stop altında "
                       f"kalırsa ya da fiyat {felaket:.2f}'in (iğne dibi -%{FELAKET_PAYI * 100:g}) altına inerse.")
        return don("CIK", "🔴 TAMAMEN ÇIK: stop kırıldı",
                   f"Fiyat {fiyat:.2f}, stop ({kaynak}) {stop:.2f} seviyesinin altında. Disiplin: pozisyonu kapatmayı değerlendirin; "
                   f"bekleyip stop'u aşağı çekmek zarar büyütür.")
    if hedef_k and fiyat >= hedef_k:
        return don("KAR_AL", "🟢 HEDEF GELDİ: kâr al",
                   f"Fiyat hedefinize ({hedef_k:.2f}) ulaştı. Yarısını satıp kalan için stop'u maliyete ({ort:.2f}) çekmek yaygın yöntemdir.")
    if tetik == "SAT":
        if kz > 0:
            return don("KAR_AL", "🟠 KÂR AL / KISMEN SAT",
                       f"Günlük sinyal: {g['etiket']}. Kârdasınız (%{kz:.1f}); kısmen satıp stop'u yukarı çekin.")
        return don("CIK", "🔴 ÇIK uyarısı (zararda)",
                   f"Günlük sinyal: {g['etiket']} ve pozisyon zararda (%{kz:.1f}). Stop'unuza göre çıkmayı değerlendirin.")
    if agirlik > tek_hisse_yuzde:
        fazla = int(np.ceil((deger - limit_tutar) / fiyat))
        return don("AZALT", "⚖️ AĞIRLIK LİMİTİ AŞILDI: azalt",
                   f"Pozisyon kasanın %{agirlik:.0f}'i; sınırınız %{tek_hisse_yuzde:g}. Yaklaşık {fazla} lot azaltmak sınırın içine döndürür.",
                   azalt_lot=fazla)
    if tetik == "ASIRI_ALIM":
        if kz > 0:
            return don("KAR_AL", "🟠 ÜST BANT: kısmen kâr al",
                       f"Aşırı alım bölgesi, %{kz:.1f} kârdasınız. Kısmen satın veya stop'u yukarı çekin; ilave yapmayın.")
        return don("TUT", "🟡 ÜST BANT: ilave yapma", "Aşırı alım bölgesi; yeni ekleme için geri çekilme bekleyin.")
    if tetik == "AL":
        if trend and kz > -3:
            risk_lot = fiyat - teknik_stop
            risk_izin = int(max_kayip_tl // risk_lot) - lot if risk_lot > 0 else 0
            agirlik_izin = int((limit_tutar - deger) // fiyat)
            ilave = max(0, min(risk_izin, agirlik_izin))
            if ilave > 0:
                return don("ILAVE", "➕ İLAVE düşünülebilir",
                           f"Günlük sinyal: {g['etiket']}, trend yukarı. Risk ve ağırlık sınırlarına göre en çok {ilave} lot "
                           f"(stop {teknik_stop:.2f}). Küçük başlayın.", ilave_lot=ilave)
            return don("TUT", "🟢 TUT (ilave için yer yok)",
                       "AL sinyali var ama ağırlık veya risk limiti dolu; ilave önerilmez.")
        return don("TUT", "🟡 TUT: zarardaki/trend aleyhindeki pozisyona ekleme yapma",
                   "AL sinyali var ama trend aşağı veya pozisyon %3'ten fazla zararda. Ortalama düşürmek zararı büyütebilir; "
                   "sinyal yalnızca yeni ve ayrı bir işlem olarak değerlendirilmeli.")
    if tetik == "IZLE":
        return don("TUT", "🟡 TUT: dipte, dönüş bekle",
                   f"Günlük sinyal: {g['etiket']}. Stop kırılmadıkça satmayın, dönüş onayı gelmeden eklemeyin.")
    return don("TUT", "⚪ TUT", f"Kural tabanlı çıkış/ilave sinyali yok (%{kz:.1f}).")


def portfoy_yukle(yol):
    """portfoy.json'u okur. Dosya yoksa boş portföy; bozuksa HATA FIRLATIR (üzerine yazıp veri kaybetmemek için)."""
    if not os.path.exists(yol):
        try:
            import streamlit as st
            v = json.loads(st.secrets["PORTFOY_JSON"])
        except Exception:
            return {"islemler": [], "hedefler": {}}
    try:
        with open(yol, encoding="utf-8") as f:
            v = json.load(f)
    except FileNotFoundError:
        return {"islemler": [], "hedefler": {}}
    if not isinstance(v, dict) or not isinstance(v.get("islemler", []), list):
        raise ValueError("beklenmeyen dosya yapısı")
    v.setdefault("islemler", [])
    v.setdefault("hedefler", {})
    return v


def portfoy_kaydet(yol, veri):
    """Atomik yazım (önce geçici dosya, sonra yer değiştirme) + önceki sürümün .bak yedeği."""
    if os.path.exists(yol):
        shutil.copy2(yol, yol + ".bak")
    gecici = yol + ".tmp"
    with open(gecici, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
    os.replace(gecici, yol)



# ============================================================ BIST dışı enstrümanlar (v1.34): altın/gümüş
EMTIA = {  # kod: (Yahoo adayları, TL'ye çevrilir mi)
    "XAUUSD": (["XAUUSD=X", "GC=F"], False), "XAGUSD": (["XAGUSD=X", "SI=F"], False),
    "XAUTRYG": (["XAUUSD=X", "GC=F"], True), "XAGTRYG": (["XAGUSD=X", "SI=F"], True)}   # ...TRYG = gram TL (ons fiyatı x USDTRY / 31,1035)
EMTIA_ESLEME = {"XAYTRYG": "XAUTRYG"}      # yaygın yazım hatası


def emtia_mi(kod):
    return str(kod).upper().replace(".IS", "") in EMTIA


def _yf_oku(yf, sembol, period, interval):
    try:
        d = yf.Ticker(sembol).history(period=period, interval=interval, auto_adjust=False)
    except Exception:
        return None
    return None if d is None or d.empty else d


def yahoo_gecmis(kod, period, interval, yf=None):
    """Yahoo mumları (Open, High, Low, Close, Volume). BIST kodu -> KOD.IS; XAUUSD/XAGUSD/XAUTRYG/XAGTRYG -> emtia (gram TL: ons x USDTRY / 31,1035).
    Boş/hata: boş DataFrame."""
    if yf is None:
        import yfinance as yf
    kod = str(kod).upper().replace(".IS", "")
    if kod not in EMTIA:
        d = _yf_oku(yf, kod + ".IS", period, interval)
        return pd.DataFrame() if d is None else d
    adaylar, tl = EMTIA[kod]
    d = None
    for a in adaylar:
        d = _yf_oku(yf, a, period, interval)
        if d is not None:
            break
    if d is None:
        return pd.DataFrame()
    d = d[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"]).copy()
    if tl:
        fx = _yf_oku(yf, "USDTRY=X", period, interval)
        if fx is None:
            return pd.DataFrame()
        k = fx["Close"].dropna()
        k = k.reindex(d.index.union(k.index)).sort_index().ffill().bfill().reindex(d.index)
        for c in ("Open", "High", "Low", "Close"):
            d[c] = d[c] * k / 31.1035
    return d.dropna(subset=["Close"])


# ============================================================ izleme listesi (hisseler.txt) ve uyarı ayarları
VARSAYILAN_LISTE = [
    "THYAO", "ASELS", "TUPRS", "AKBNK", "BIMAS",
    "EREGL", "KCHOL", "SAHOL", "GARAN", "YKBNK",
    "ISCTR", "SISE", "FROTO", "TOASO", "TCELL",
    "TTKOM", "PGSUS", "SASA", "HEKTS", "KOZAL",
    "PETKM", "ARCLK", "MGROS", "ENKAI", "ASTOR",
]
# BIST 100 endeksi bileşenleri (aday taraması evreni). Kaynak: Borsa İstanbul 01.10.2026-31.12.2026 dönemi listesi
# (yatirimci.ai, 28.11.2026 tarihli döküm). Liste her çeyrekte değişir; sonraki değişiklik 01.01.2027'de.
# Güncellemek için klasöre evren.txt koyun (her satıra bir kod, hisseler.txt gibi): varsa taranacak evren o olur.
EVREN = [
    "ASELS", "TUPRS", "BIMAS", "THYAO", "AKBNK", "YKBNK", "KCHOL", "EREGL", "ISCTR", "GARAN",
    "SAHOL", "TCELL", "ASTOR", "ENKAI", "CCOLA", "TAVHL", "FROTO", "SISE", "MGROS", "MPARK",
    "SASA", "PGSUS", "EKGYO", "TOASO", "AEFES", "TRALT", "ENJSA", "KRDMD", "HALKB", "ENERY",
    "GUBRF", "TTKOM", "GLYHO", "BRSAN", "PETKM", "MAVI", "VAKBN", "TRMET", "OYAKC", "AGHOL",
    "AHGAZ", "AKSEN", "ALARK", "TKFEN", "ANSGR", "AKSA", "DOHOL", "RGYAS", "TABGD", "RYSAS",
    "TURSG", "CIMSA", "AYGAZ", "SOKM", "CVKMD", "TRGYO", "ISMEN", "ULKER", "TSKB", "OTKAR",
    "DOAS", "GLRMK", "CWENE", "ARCLK", "TTRAK", "ALBRK", "HEKTS", "ISDMR", "TCKRC", "TRENJ",
    "CANTE", "BTCIM", "ECILC", "ANHYT", "GRSEL", "SNGYO", "KCAER", "EGEEN", "AKFYE", "TUKAS",
    "ODAS", "BRYAT", "FENER", "BERA", "ENTRA", "EGGUB", "ALTNY", "LMKDC", "PAHOL", "GWIND",
    "KARSN", "ECZYT", "ZOREN", "OBAMS", "KORDS", "EUREN", "KATMR", "AKCNS", "VESTL", "BINHO",
]
UYARI_AYAR_VARSAYILAN = {"kasa": 100000, "risk_yuzde": 1.0, "tek_hisse_yuzde": 25, "maliyet_yuzde": 0.05,
                         "otomatik_risk": True, "kontrol_saatleri": ["11:00", "14:00", "18:20"],
                         "aday_saati": "18:30", "ozet_saati": "18:45",
                         "ufuk": "orta_uzun"}                 # v1.26: orta_uzun | kisa (pozisyon karar mantığı)   # v1.8: bu iki anahtar eskiden okunmuyordu
_KOD_DESEN = re.compile(r"^[A-Z][A-Z0-9]{1,7}$")          # harfle başlamalı: "333", "75" gibi sayılar kod sayılmaz
_ESKI_KELIMELER = {"IZLE", "İZLE", "POZISYONDA", "POZİSYONDA"}   # eski hisseler.txt biçimindeki durum sözcükleri
_LISTE_BASLIK = ("# İzleme listesi: her satıra bir hisse kodu (örn. THYAO). '#' ile başlayan satırlar yok sayılır.\n"
                 "# Uygulama ve Telegram uyarı programı (uyari.py) aynı listeyi kullanır. Elle düzenleyebilirsiniz;\n"
                 "# uygulama veya Telegram listeyi değiştirince bu açıklama satırları yeniden yazılır.\n")


def saat_oku(metin):
    """İşlem saati girişi: '10:35', '10.35', '1035' -> '10:35'. Boş -> '' (saat isteğe bağlı). Geçersiz -> None."""
    t = str(metin or "").strip().replace(" ", "")
    if not t:
        return ""
    m = re.fullmatch(r"(\d{1,2})[:.]?(\d{2})", t)
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    return f"{h:02d}:{mi:02d}" if h < 24 and mi < 60 else None


def kod_temizle(kod):
    """'thyao', ' THYAO.IS ' -> 'THYAO'. Geçersiz kodda None döner."""
    k = str(kod).strip().upper().replace(".IS", "")
    k = EMTIA_ESLEME.get(k, k)
    return k if _KOD_DESEN.match(k) else None


def _atomik_yaz(yol, metin):
    gecici = yol + ".tmp"
    with open(gecici, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)
    os.replace(gecici, yol)


TREND_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trend_cizgileri.json")
TREND_PORT = 8765          # app.py'nin açtığı yerel (127.0.0.1) kayıt sunucusu; grafik buraya çizgileri yazar (v1.18)
TREND_LIMIT = 30


def _trend_kod(kod):
    return re.sub(r"[^A-Za-z0-9._-]", "", str(kod or ""))[:20]


def _trend_gecerli(c):
    try:
        return (isinstance(c, dict) and isinstance(c["id"], (int, float)) and isinstance(c["renk"], str)
                and all(isinstance(c[u]["t"], (int, float)) and isinstance(c[u]["p"], (int, float)) for u in ("a", "b")))
    except Exception:
        return False


def trend_oku(kod):
    """trend_cizgileri.json'dan hissenin çizgileri. Dosya yok/bozuk: [] (okunamayan dosyaya dokunulmaz)."""
    k = _trend_kod(kod)
    try:
        with open(TREND_YOLU, encoding="utf-8") as f:
            return [c for c in (json.load(f).get(k) or []) if _trend_gecerli(c)][:TREND_LIMIT]
    except Exception:
        return []


def trend_yaz(kod, liste):
    """Hissenin çizgilerini dosyaya yazar (diğer hisselere dokunmaz). Döner: yazılan çizgi sayısı."""
    k = _trend_kod(kod)
    if not k or not isinstance(liste, list):
        raise ValueError("geçersiz kod/liste")
    liste = [c for c in liste if _trend_gecerli(c)][:TREND_LIMIT]
    try:
        with open(TREND_YOLU, encoding="utf-8") as f:
            tum = json.load(f)
        if not isinstance(tum, dict):
            tum = {}
    except FileNotFoundError:
        tum = {}
    tum[k] = liste                      # bozuk dosyada json hatası fırlar: üzerine yazılmaz
    _atomik_yaz(TREND_YOLU, json.dumps(tum, ensure_ascii=False))
    return len(liste)


def liste_yukle(yol):
    """hisseler.txt'yi okur. Dosya yoksa None (çağıran varsayılanla oluşturur). Satır başına bir kod; virgül/boşlukla
    ayrılmış kodlar ve '#' yorumları kabul edilir; tekrarlar ve geçersiz kodlar atılır, sıra korunur."""
    try:
        with open(yol, encoding="utf-8-sig") as f:
            metin = f.read()
    except FileNotFoundError:
        return None
    kodlar = []
    for satir in metin.splitlines():
        satir = satir.split("#", 1)[0]
        for parca in re.split(r"[,\s;]+", satir):
            k = kod_temizle(parca) if parca else None
            if k and k not in _ESKI_KELIMELER and k not in kodlar:
                kodlar.append(k)
    return kodlar


def liste_kaydet(yol, kodlar):
    temiz = []
    for k in kodlar:
        k = kod_temizle(k)
        if k and k not in temiz:
            temiz.append(k)
    _atomik_yaz(yol, _LISTE_BASLIK + "\n".join(temiz) + ("\n" if temiz else ""))
    return temiz


def ayar_yukle(yol):
    """uyari_ayar.json + varsayılanlar. Dosya yoksa/bozuksa varsayılanlar (bozuksa ikinci değer hata metnidir)."""
    ayar, hata = dict(UYARI_AYAR_VARSAYILAN), ""
    try:
        with open(yol, encoding="utf-8") as f:
            v = json.load(f)
        if isinstance(v, dict):
            ayar.update({k: v[k] for k in v if k in UYARI_AYAR_VARSAYILAN})
        else:
            hata = "beklenmeyen dosya yapısı"
    except FileNotFoundError:
        pass
    except Exception as e:
        hata = str(e)
    return ayar, hata


# ============================================================ Revised Strategy v3 helpers
def atr14_daily(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Günlük veri için ATR (Ortalama Gerçek Aralık)."""
    h, l, c = df["High"], df["Low"], df["Close"]
    tr = pd.Series(_tr(h.to_numpy(float), l.to_numpy(float), c.to_numpy(float)), index=df.index)
    return tr.rolling(n).mean()


def xu100_regime_ok(xu100_df: pd.DataFrame | None, n: int = 50) -> pd.Series | None:
    """XU100 kapanışının EMA50 üzerinde en az 2 ardışık gün kalmış mı?
    Döner: aynı uzunluktaki boolean Series (True = regime uygun) veya None."""
    if xu100_df is None or xu100_df.empty or len(xu100_df) < n + 5:
        return None
    c = xu100_df["Close"].astype(float)
    ema50 = _ema(c, n).to_numpy()
    above = c.to_numpy(float) > ema50
    result = np.full(len(c), False)
    result[1:] = above[1:] & above[:-1]
    return pd.Series(result, index=xu100_df.index)


def _align_xu100(xu100_ok: pd.Series | None, hedef_index) -> np.ndarray:
    """XU100 regime diziğini hedef hissenin tarih indeksine eşleştirir."""
    if xu100_ok is None:
        return np.ones(len(hedef_index), dtype=bool)
    ok = np.zeros(len(hedef_index), dtype=bool)
    for i, ts in enumerate(hedef_index):
        ts_norm = pd.Timestamp(ts).date()
        for xu_ts, val in xu100_ok.items():
            if pd.Timestamp(xu_ts).date() == ts_norm:
                ok[i] = bool(val)
                break
    return ok


def ayar_guncelle(yol, **degerler):
    """Verilen anahtarları dosyaya yazar (diğerlerine dokunmaz). Değişiklik yoksa yazmaz. Döner: yazıldı mı."""
    try:
        with open(yol, encoding="utf-8") as f:
            mevcut = json.load(f)
        if not isinstance(mevcut, dict):
            mevcut = {}
    except FileNotFoundError:
        mevcut = {}
    except Exception:
        return False                       # bozuk dosyanın üzerine yazma
    yeni = {**mevcut, **degerler}
    if yeni == mevcut:
        return False
    _atomik_yaz(yol, json.dumps(yeni, ensure_ascii=False, indent=2))
    return True


def gunluk_sinyal_v3(df: pd.DataFrame, xu_ok_bool: bool) -> dict | None:
    """Revised Strategy v3 entry signal for live scanning.

    Kurallar (hepsi aynı anda doğru olmalı):
      1) close > EMA50 (fiyat uzun vadeli trendin üzerinde)
      2) EMA12 > EMA50 (kısa vadeli momentum uyumlu)
      3) 40 <= RSI <= 75 (momentum aşırı değil)
      4) RVOL >= 1.2 (hacım patlaması var)
      5) xu_ok_bool == True (XU100 EMA50 üzerinde 2 ardışık gün)

    Döner: {"tetik": "AL", "etiket": "...", "entry": float, "stop": float,
            "risk": float, "atr": float, "rsi": float, "rvol": float}
            veya None (sinyal yok).
    """
    if df is None or len(df) < 60:
        return None
    c = df["Close"].to_numpy(float)
    o = df["Open"].to_numpy(float)
    h = df["High"].to_numpy(float)
    l = df["Low"].to_numpy(float)
    v = df["Volume"].to_numpy(float)
    n = len(df)

    close_s = df["Close"].astype(float)
    ema50 = _ema(close_s, 50).to_numpy()
    ema12 = _ema(close_s, 12).to_numpy()
    rsi_s = rsi(close_s).to_numpy()
    atr_s = atr14_daily(df, 14).to_numpy()

    rvol = np.full(n, np.nan)
    for i in range(20, n):
        onceki_ort = v[i - 20:i].mean()
        if onceki_ort > 0:
            rvol[i] = v[i] / onceki_ort

    i = n - 1  # son gün

    if (
        not xu_ok_bool
        or c[i] <= ema50[i]
        or ema12[i] <= ema50[i]
        or np.isnan(rsi_s[i])
        or not (40 <= rsi_s[i] <= 75)
        or np.isnan(rvol[i])
        or rvol[i] < 1.2
    ):
        return None

    entry_price = o[i]  # bugsün açılış (tarama sonrası ertesi gün açılış için bir sonraki gün)
    atr_val = atr_s[i] if not np.isnan(atr_s[i]) else (c[i] * 0.02)
    stop_price = entry_price - 1.5 * atr_val
    risk = entry_price - stop_price

    if risk <= 0 or entry_price <= stop_price:
        return None

    return {
        "tetik": "AL",
        "etiket": "🟢 v3 AL: trend momentum",
        "entry": round(entry_price, 2),
        "stop": round(stop_price, 2),
        "risk": round(risk, 4),
        "atr": round(atr_val, 4),
        "rsi": round(float(rsi_s[i]), 1),
        "rvol": round(float(rvol[i]), 2),
    }


def gunluk_backtest_v3(
    df: pd.DataFrame,
    xu100_df: pd.DataFrame | None = None,
    kasa: float = 100000.0,
    risk_yuzde: float = 1.0,
    maliyet: float = 0.0005,
    komisyon_yuzde: float = 0.0,
    min_gun: int = 150,
) -> pd.DataFrame:
    if df is None or len(df) < min_gun + 60:
        return pd.DataFrame()

    c = df["Close"].to_numpy(float)
    o = df["Open"].to_numpy(float)
    h = df["High"].to_numpy(float)
    l = df["Low"].to_numpy(float)
    v = df["Volume"].to_numpy(float)
    idx = df.index
    n = len(df)

    close_s = df["Close"].astype(float)
    ema50 = _ema(close_s, 50).to_numpy()
    ema12 = _ema(close_s, 12).to_numpy()
    ema25 = _ema(close_s, 25).to_numpy()
    rsi_s = rsi(close_s).to_numpy()
    atr_s = atr14_daily(df, 14).to_numpy()

    rvol = np.full(n, np.nan)
    for i in range(20, n):
        onceki_ort = v[i - 20:i].mean()
        if onceki_ort > 0:
            rvol[i] = v[i] / onceki_ort

    xu_ok = _align_xu100(xu100_regime_ok(xu100_df), idx)

    # Komisyon: %0.25 round-trip = %0.125 tek yön (her iki yönde de uygulanır)
    kom = komisyon_yuzde / 2.0

    sonuc = []
    poz = None

    for i in range(55, n - 1):
        if poz is not None:
            entry = poz["entry"]
            stop = poz["stop"]
            risk = poz["risk"]
            lot = poz["lot"]
            partial = poz["partial_exited"]
            reached_1r = poz["reached_1r"]
            days = poz["days"] + 1
            hedef_2r = entry + 2.0 * risk
            hedef_1r = entry + 1.0 * risk

            if not reached_1r and h[i] >= hedef_1r:
                reached_1r = True

            exit_price = None
            exit_reason = None

            if o[i] < stop:
                exit_price = o[i]
                exit_reason = "gap_stop"
            elif l[i] <= stop:
                exit_price = stop
                exit_reason = "stop"
            elif not partial and h[i] >= hedef_2r:
                kismi_lot = lot // 2 if lot // 2 > 0 else 1
                # Komisyon uygulanmış net R: giriş ve çıkış her iki yönde %0.125
                entry_efektif = entry * (1 + kom)
                cikis_efektif = hedef_2r * (1 - kom)
                r_kismi = (cikis_efektif - entry_efektif) / risk if risk > 0 else 0.0
                sonuc.append({
                    "Tarih": str(idx[i].date()),
                    "Giriş": round(entry, 2),
                    "Stop": round(stop, 2),
                    "ATR": round(poz["atr"], 4),
                    "Çıkış": round(hedef_2r, 2),
                    "Sebep": "kismi_2R",
                    "R": round(r_kismi, 3),
                    "Gün": days,
                    "Lot": kismi_lot,
                    "Tutar": round(kismi_lot * hedef_2r, 2),
                })
                poz["partial_exited"] = True
                poz["stop"] = entry
                poz["trailing_stop"] = entry
                stop = entry
                partial = True
                continue
            elif partial and c[i] < ema25[i]:
                exit_price = c[i]
                exit_reason = "ema25_trail"
            elif days >= 20 and not reached_1r:
                exit_price = c[i]
                exit_reason = "time_stop"

            if exit_price is not None:
                entry_efektif = entry * (1 + kom)
                cikis_efektif = exit_price * (1 - kom)
                r_multiple = (cikis_efektif - entry_efektif) / risk if risk > 0 else 0.0
                sonuc.append({
                    "Tarih": str(idx[i].date()),
                    "Giriş": round(entry, 2),
                    "Stop": round(poz["stop"], 2),
                    "ATR": round(poz["atr"], 4),
                    "Çıkış": round(exit_price, 2),
                    "Sebep": exit_reason,
                    "R": round(r_multiple, 3),
                    "Gün": days,
                    "Lot": lot,
                    "Tutar": round(lot * exit_price, 2),
                })
                poz = None
                continue

            poz["days"] = days
            poz["reached_1r"] = reached_1r

        elif poz is None:
            if (
                c[i] > ema50[i]
                and ema12[i] > ema50[i]
                and not np.isnan(rsi_s[i])
                and 40 <= rsi_s[i] <= 75
                and not np.isnan(rvol[i])
                and rvol[i] >= 1.2
                and xu_ok[i]
            ):
                entry_price = o[i + 1]
                atr_val = atr_s[i] if not np.isnan(atr_s[i]) else (c[i] * 0.02)
                stop_price = entry_price - 1.5 * atr_val
                risk = entry_price - stop_price

                if risk > 0 and entry_price > stop_price:
                    max_risk_tl = kasa * risk_yuzde / 100
                    lot = int(max_risk_tl // (risk * (1 + maliyet)))
                    if lot > 0:
                        poz = {
                            "entry": entry_price,
                            "entry_idx": i + 1,
                            "entry_date": str(idx[i + 1].date()),
                            "stop": stop_price,
                            "atr": atr_val,
                            "risk": risk,
                            "lot": lot,
                            "days": 0,
                            "reached_1r": False,
                            "partial_exited": False,
                            "trailing_stop": stop_price,
                        }

    if poz is not None:
        entry = poz["entry"]
        risk = poz["risk"]
        last_c = c[-1]
        entry_efektif = entry * (1 + kom)
        cikis_efektif = last_c * (1 - kom)
        r_multiple = (cikis_efektif - entry_efektif) / risk if risk > 0 else 0.0
        sonuc.append({
            "Tarih": str(idx[-1].date()),
            "Giriş": round(entry, 2),
            "Stop": round(poz["stop"], 2),
            "ATR": round(poz["atr"], 4),
            "Çıkış": round(last_c, 2),
            "Sebep": "son_mum",
            "R": round(r_multiple, 3),
            "Gün": poz["days"],
            "Lot": poz["lot"],
            "Tutar": round(poz["lot"] * last_c, 2),
        })

    return pd.DataFrame(sonuc)

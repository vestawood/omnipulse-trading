"""Aday taraması (v1.31): yalnızca BIST 100 hisselerini (analiz.EVREN ya da evren.txt) günlük kurallarla tarar, geçmiş sınaması ve 10.000 yollu simülasyonla süzer,
kanıtı en güçlü en fazla birkaç hisseyi 'aday' olarak sıralar. Streamlit gerektirmez; uyari.py tarafından kullanılır.

Bu bir 'AL' emri değil, kural tabanlı bir ön eleme listesidir: geçmiş ve simülasyon geleceği garanti etmez.
"""
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

import analiz as A

MIN_GUN = 150               # simülasyon ve kural geçmişi için en az günlük mum
MIN_HACIM_TL = 5_000_000    # son 20 günün ortalama günlük işlem tutarı (TL); altı elenir
MIN_KR = 1.2                # asgari kazanç/risk oranı ((hedef - fiyat) / (fiyat - stop)); altı elenir (v1.13)
SIM_GUN = 15
SIM_YOL = 10000


def _tl(x, o=0):
    return f"{x:,.{o}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _fy(x):
    return _tl(x, 2)


def _emojisiz(t):
    import re
    return re.sub(r"^[^\w]+", "", str(t)).strip()


def evren(ozel=None):
    """Taranacak kodlar: yalnızca BIST 100 (analiz.EVREN; evren.txt varsa `ozel` olarak o). İzleme listesi taramaya
    katılmaz. Elde tutulan hisseler DAHİLDİR (v1.6): aday çıkarlarsa 'elinizde' notuyla ve ekleme önerisi/uyarısıyla gösterilir."""
    kodlar = []
    for k in (ozel or A.EVREN):
        if k not in kodlar:
            kodlar.append(k)
    return kodlar


def _degerlendir(kod, df, g, tr, plan_fn, dip_fn, ayar, carpan):
    """AL sinyali veren bir hisseyi süzer. Döner: (aday sözlüğü, None) veya (None, elenme sebebi)."""
    fiyat = float(df["Close"].iloc[-1])
    if len(df) < MIN_GUN:
        return None, f"yetersiz veri ({len(df)} gün)"
    hacim = float((df["Close"] * df["Volume"]).iloc[-20:].mean())
    if hacim < MIN_HACIM_TL:
        return None, f"işlem hacmi düşük (günlük ≈ {hacim / 1e6:.1f} milyon TL)"
    p = plan_fn(df, fiyat, ayar, carpan)
    if not p:
        return None, "stop hesaplanamadı"
    if not p["hedef"]:
        return None, "hedef (orta bant) fiyatın altında: kazanç alanı yok"
    if p["lot"] <= 0:
        return None, "risk/ağırlık sınırlarına göre lot çıkmıyor"
    kr = (p["hedef"] - fiyat) / (fiyat - p["stop"]) if fiyat > p["stop"] else 0.0
    if kr < MIN_KR:
        return None, f"kazanç/risk düşük ({kr:.1f} < {MIN_KR:g}): hedef stopa göre çok yakın"
    sim = A.gunluk_simulasyon(df, fiyat, p["stop"], p["hedef"], SIM_YOL, SIM_GUN)
    if not sim:
        return None, "simülasyon yapılamadı"
    if sim["beklenen_r"] <= 0:
        return None, (f"simülasyonda beklenen R ≤ 0 ({sim['beklenen_r']:+.2f}; hedefe %{sim['hedef_yuzde']:.0f}, "
                      f"stopa %{sim['stop_yuzde']:.0f})")
    dip_turu = "dip dönüşü" in g["etiket"]
    kendi = A.ozet(tr, 1) if (dip_turu and tr is not None and not tr.empty) else None
    if kendi and kendi["islem"] >= 5 and kendi["ort_r"] < 0:
        return None, f"bu hissede dip dönüşü geçmişte kaybettirmiş ({kendi['islem']} işlem, ort. {kendi['ort_r']:+.2f} R)"
    dip_durum = None
    if dip_turu:
        d = dip_fn(kod)
        dip_durum = (d or {}).get("dip_durum")
        if dip_durum == "uymuyor":
            return None, "uzun geçmişte (Araştırma) bu hissede dip dönüşü tutmamış"
    trend = bool(g.get("trend_yukari"))
    zayif = []
    if not trend:
        zayif.append("trend aşağı: küçük lot, kısa vade")
    if dip_turu and dip_durum != "uyuyor":
        zayif.append("uzun geçmiş uyumu kanıtlanmamış")
    if not dip_turu:
        zayif.append("bu sinyal türü (trend içi geri çekilme) geçmişte sınanmadı")
    if sim["beklenen_r"] < 0.15:
        zayif.append("simülasyon avantajı küçük")
    iyi_kendi = bool(kendi and kendi["islem"] >= 5 and kendi["ort_r"] > 0)
    puan = sim["beklenen_r"] * (1.0 if trend else 0.6) + (0.15 if dip_durum == "uyuyor" else 0) + (0.1 if iyi_kendi else 0)
    return {"kod": kod, "fiyat": fiyat, "g": g, "plan": p, "sim": sim, "kendi": kendi, "dip_durum": dip_durum,
            "dip_turu": dip_turu, "zayif": zayif, "isik": "🟢" if not zayif else "🟡", "puan": puan, "hacim": hacim}, None


def tara(kodlar, veri_fn, plan_fn, dip_fn, ayar, carpan, bugun, isci=6, elde_fn=None, strict_mode=False, strategy="v2", xu100_df=None):
    """kodlar: taranacaklar. veri_fn(kod) -> (df|None, sebep); plan_fn(df, fiyat, ayar, carpan); dip_fn(kod) -> {'dip_durum'}|None;
    elde_fn(kod, df) -> elde tutulan hisse için {lot, ort, kz_yuzde, karar, etiket, ilave_lot, aciklama} (elde değilse None).
    Döner: {taranan, veri_yok, al, adaylar (puana göre sıralı), elenen [(kod, sebep)], havuz, carpan, son_mum}."""
    sonuc = {"taranan": 0, "veri_yok": [], "al": 0, "adaylar": [], "elenen": [], "havuz": None,
             "carpan": carpan, "son_mum": None}

    def getir(k):
        sebep = ""
        for _ in range(2):                                    # geçici Yahoo hatasına karşı bir kez daha dene
            df, sebep = veri_fn(k)
            if df is not None:
                return k, df, ""
            time.sleep(0.5)
        return k, None, sebep

    with ThreadPoolExecutor(isci) as ex:
        okunan = list(ex.map(getir, kodlar))
    veriler = {}
    for k, df, sebep in okunan:
        if df is None:
            sonuc["veri_yok"].append((k, sebep))
        elif (bugun - df.index[-1].date()).days > 5:
            sonuc["veri_yok"].append((k, "veri bayat"))
        else:
            veriler[k] = df
    sonuc["taranan"] = len(veriler)
    if not veriler:
        return sonuc
    sonuc["son_mum"] = max(df.index[-1].date() for df in veriler.values())
    gecmis, havuz = {}, []

    # --- Strategy v3: XU100 regime (2-day hysteresis) computed once per scan ---
    xu_ok_map = {}
    if strategy == "v3" and xu100_df is not None:
        from analiz import xu100_regime_ok, _align_xu100
        xu_ok_series = xu100_regime_ok(xu100_df)
        if xu_ok_series is not None:
            for k, df_v in veriler.items():
                xu_ok_map[k] = _align_xu100(xu_ok_series, df_v.index)
    for k, df in veriler.items():                              # kuralın geçmişi: hisse bazında ve tüm evrende havuzlu
        try:
            if strategy == "v3":
                tr = A.gunluk_backtest_v3(df, xu100_df=xu100_df)
            else:
                tr = A.gunluk_backtest(df, strict_mode=strict_mode)
        except Exception:
            tr = pd.DataFrame()
        gecmis[k] = tr
        if not tr.empty:
            havuz.append(tr)
    if havuz:
        sonuc["havuz"] = A.ozet(pd.concat(havuz, ignore_index=True), len(veriler))
    for k, df in veriler.items():
        if strategy == "v3":
            g = A.gunluk_sinyal_v3(df, xu_ok_map.get(k, False))
        else:
            g = A.gunluk_sinyal(df, strict_mode=strict_mode)
        if not g or g["tetik"] != "AL":
            continue
        sonuc["al"] += 1
        try:
            aday, sebep = _degerlendir(k, df, g, gecmis.get(k), plan_fn, dip_fn, ayar, carpan)
        except Exception as e:
            aday, sebep = None, f"değerlendirme hatası ({str(e)[:60]})"
        if aday:
            aday["elde"] = None
            if elde_fn:
                try:
                    aday["elde"] = elde_fn(k, df)
                except Exception:
                    aday["elde"] = None
            sonuc["adaylar"].append(aday)
        else:
            sonuc["elenen"].append((k, sebep))
    sonuc["adaylar"].sort(key=lambda a: a["puan"], reverse=True)
    return sonuc


DIP_YAZI = {"uyuyor": "uyuyor ✅", "belirsiz": "belirsiz ❔", "uymuyor": "uymuyor ❌", None: "hesaplanamadı"}


def aday_blok(i, a):
    g, p, sm, y = a["g"], a["plan"], a["sim"], _fy
    hedef_uz = (p["hedef"] / a["fiyat"] - 1) * 100
    kazanc_risk = (p["hedef"] - a["fiyat"]) / (a["fiyat"] - p["stop"])
    e = a.get("elde")
    satir = [f"{a['isik']} {i}) {a['kod']} {y(a['fiyat'])}: {_emojisiz(g['etiket'])}" + ("  [📦 ELİNİZDE]" if e else ""),
             f"   Plan: stop {y(p['stop'])} (önceki 5 günün dibi, fiyata %{p['risk_pct']:.1f} uzak), "
             f"hedef {y(p['hedef'])} (orta bant, %{hedef_uz:.1f} uzak; kazanç/risk ≈ {kazanc_risk:.1f}). "
             + ("" if e else f"Örnek: {p['lot']} lot ≈ {_tl(p['tutar'])} TL, stopta en çok {_tl(p['risk_tl'])} TL kayıp."),
             f"   Simülasyon ({_tl(SIM_YOL)} yol, en çok {SIM_GUN} gün, eğilim çıkarılmış): hedefe %{sm['hedef_yuzde']:.0f}, "
             f"stopa %{sm['stop_yuzde']:.0f}, süre dolunca açık %{sm['acik_yuzde']:.0f}; beklenen {sm['beklenen_r']:+.2f} R."]
    if e:
        ust = (f"   Elinizde: {e['lot']} lot, ort. maliyet {y(e['ort'])}, K/Z %{e['kz_yuzde']:+.1f}. ")
        if e["karar"] == "ILAVE" and e.get("ilave_lot", 0) > 0:
            ust += f"➕ Ekleme düşünülebilir: en çok {e['ilave_lot']} lot (risk ve ağırlık sınırlarına göre)."
        else:
            ust += f"⛔ Ekleme önerilmez: pozisyon kararınız «{_emojisiz(e['etiket'])}» (ayrıntı için /{a['kod']})."
        satir.append(ust)
    k = a["kendi"]
    if a["dip_turu"]:
        gecmis = (f"bu hissede dip dönüşü son 2 yılda {k['islem']} işlem, kazanma %{k['kazanma']:.0f}, ort. {k['ort_r']:+.2f} R"
                  if k else "bu hissede kuralın son 2 yılda işlemi yok")
        satir.append(f"   Geçmiş: {gecmis}. Uzun geçmiş uyumu: {DIP_YAZI.get(a['dip_durum'], '?')}.")
    if a["zayif"]:
        satir.append("   Dikkat: " + "; ".join(a["zayif"]) + ".")
    satir.append(f"   Vazgeç: fiyat {y(p['stop'])} altına inerse ya da ertesi günler kapanış düşerek sinyali bozarsa "
                 + ("eklemeyin." if e else "girmeyin."))
    return "\n".join(x.rstrip() for x in satir)


ISIK_NOTU = "Işıklar: 🟢 kanıtlar birbirini destekliyor · 🟡 aday ama zayıf noktalar var (Dikkat satırına bakın)"
UYARI_NOTU = ("Not: bu bir AL emri değil, kural tabanlı ön elemedir. Çok sayıda hisse taranınca tesadüfen iyi görünenler de çıkar; "
              "simülasyon geçmiş mumları karıştırır, haber ve piyasa şokunu bilmez. Veri ~15 dk gecikmelidir. "
              "Tavsiye değildir; işlemden önce Fiba ekranından teyit edin.")


def metin(s, en_fazla=5, simdi=None):
    """Tarama sonucunu Telegram metnine çevirir (bloklar boş satırla ayrılır)."""
    ust = "🔎 ADAY TARAMASI" + (f" ({simdi:%d.%m.%Y %H:%M})" if simdi else "")
    if not s["taranan"]:
        return ust + "\n⚠️ Hiç hisse için veri alınamadı. İnternet bağlantısını kontrol edip tekrar deneyin (/aday)."
    adaylar = s["adaylar"][:en_fazla]
    ozet = [ust, f"{s['taranan']} hisse tarandı (son mum {s['son_mum']:%d.%m.%Y}); {s['al']} tanesinde AL sinyali var, "
                 f"filtrelerden {len(s['adaylar'])} tanesi geçti" + (f", en iyi {len(adaylar)} tanesi aşağıda." if adaylar else ".")]
    h = s.get("havuz")
    if h:
        if h["anlamli"]:
            yorum = "Hata payıyla bile pozitif."
        elif h["ort_r"] > 0:
            yorum = "Pozitif ama kanıt yetersiz."
        else:
            yorum = "Ortalama negatif: kural genel olarak kanıt vermiyor, adaylara temkinli bakın."
        ozet.append(f"Kuralın geçmişi (tüm evren, son ~2 yıl): dip dönüşü {h['islem']} işlem, kazanma %{h['kazanma']:.0f}, "
                    f"ort. {h['ort_r']:+.2f} R (± {h['hata']:.2f}). {yorum}")
    if s["carpan"] < 1:
        ozet.append(f"Piyasa oynaklığı yüksek: örnek lotlar ×{s['carpan']:g} küçültüldü.")
    bloklar = ["\n".join(ozet)]
    if not adaylar:
        bloklar.append("Bugün filtrelerden geçen aday yok: beklemek de bir karardır.")
    for i, a in enumerate(adaylar, 1):
        bloklar.append(aday_blok(i, a))
    elenen = s["elenen"] + [(a["kod"], "sıralamada ilk %d dışında" % en_fazla) for a in s["adaylar"][en_fazla:]]
    if elenen:
        satir = ["Elenenler (AL sinyali var ama):"] + [f"• {k}: {sebep}" for k, sebep in elenen[:12]]
        if len(elenen) > 12:
            satir.append(f"• ... ve {len(elenen) - 12} hisse daha")
        bloklar.append("\n".join(satir))
    if s["veri_yok"]:
        bloklar.append("⚠️ Veri alınamayan/bayat: " + ", ".join(k for k, _ in s["veri_yok"][:15])
                       + (f" ... (+{len(s['veri_yok']) - 15})" if len(s["veri_yok"]) > 15 else ""))
    bloklar.append(ISIK_NOTU + "\n" + UYARI_NOTU)
    return "\n\n".join(bloklar)


def v3_tara(veri_fn, plan_fn, dip_fn, ayar, carpan, bugun, isci=6, elde_fn=None, xu100_df=None):
    """Strategy v3: tam BIST 100 evrünü tarar, yalnızca AL sinyali verenleri döndürür.
    portfoy.json'a yazılmaz; sadece ekrana/Telegram'a rapor için aday listesi üretir.
    """
    kodlar = A.EVREN
    return tara(
        kodlar, veri_fn, plan_fn, dip_fn, ayar, carpan, bugun,
        isci=isci, elde_fn=elde_fn, strategy="v3", xu100_df=xu100_df
    )

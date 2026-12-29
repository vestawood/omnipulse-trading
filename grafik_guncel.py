"""Grafik için güncel gün mumu, başlıktaki son fiyat ve belirgin fiyat çizgisi."""
import json
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
import yfinance as yf

import analiz as A
import trend_kullanici

ISTANBUL = ZoneInfo("Europe/Istanbul")
trend_kullanici.kur()


def _ist(ts):
    ts = pd.Timestamp(ts, unit="s", tz="UTC") if isinstance(ts, (int, float)) else pd.Timestamp(ts)
    return ts.tz_localize(ISTANBUL) if ts.tzinfo is None else ts.tz_convert(ISTANBUL)


@st.cache_data(ttl=120, show_spinner=False)
def bugunun_mumu(sembol):
    """Son işlem gününün 5 dk verisinden günlük OHLCV üretir. Veri yoksa None."""
    try:
        hisse = yf.Ticker(str(sembol).upper().replace(".IS", "") + ".IS")
        d = hisse.history(period="1d", interval="5m", auto_adjust=False)
        d = d.dropna(subset=["Open", "High", "Low", "Close"])
        if d.empty:
            return None
        tarih = _ist(d.index[-1]).date()
        mum = {"tarih": tarih, "Open": float(d["Open"].iloc[0]), "High": float(d["High"].max()),
               "Low": float(d["Low"].min()), "Close": float(d["Close"].iloc[-1]), "Volume": float(d["Volume"].sum())}
    except Exception:
        return None
    try:  # kapanış seansı fiyatı 5 dk mumlarda olmayabilir
        bilgi = hisse.history_metadata
        fiyat = float(bilgi["regularMarketPrice"])
        if fiyat > 0 and _ist(bilgi["regularMarketTime"]).date() == tarih:
            mum.update(Close=fiyat, High=max(mum["High"], fiyat), Low=min(mum["Low"], fiyat))
    except Exception:
        pass
    return mum


def gunluk_birlestir(df, mum):
    """Günlük veriye güncel gün mumunu ekler ya da aynı günün satırını günceller."""
    if df.empty or mum is None:
        return df
    son = df.index[-1]
    son_tarih = _ist(son).date()
    if mum["tarih"] < son_tarih:
        return df
    d = df.copy()
    d["Volume"] = d["Volume"].astype(float)
    if mum["tarih"] == son_tarih:
        d.loc[son, "High"] = max(d.loc[son, "High"], mum["High"])
        d.loc[son, "Low"] = min(d.loc[son, "Low"], mum["Low"])
        d.loc[son, "Close"] = mum["Close"]
        d.loc[son, "Volume"] = max(d.loc[son, "Volume"], mum["Volume"])
    else:
        yeni = pd.Timestamp(mum["tarih"])
        if df.index.tz is not None:
            yeni = yeni.tz_localize(df.index.tz)
        for kolon in ("Open", "High", "Low", "Close", "Volume"):
            d.loc[yeni, kolon] = mum[kolon]
    return d


def _tr(x, isaret=False):
    s = f"{x:+,.2f}" if isaret else f"{x:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def grafik_hazirla(df, sembol, aralik):
    """Başlığa son/kapanış fiyatını yazar; günlük grafikte güncel mumu tamamlar."""
    st.session_state["grafik_son"] = None
    if A.emtia_mi(sembol):
        return df
    mum = bugunun_mumu(sembol)
    gunluk = gunluk_birlestir(A.yahoo_gecmis(sembol, "1mo", "1d", yf), mum)
    if not gunluk.empty:
        kapanislar = gunluk["Close"].dropna()
        son = float(kapanislar.iloc[-1])
        yuzde = f" (%{_tr((son / float(kapanislar.iloc[-2]) - 1) * 100, True)})" if len(kapanislar) > 1 else ""
        st.session_state["grafik_son"] = round(son, 2)
        st.markdown(f"#### Son / Kapanış: {_tr(son)} TL{yuzde}")
        st.caption(f"Veri günü: {_ist(kapanislar.index[-1]):%d.%m.%Y} · Yahoo verisi gecikmeli olabilir.")
    return gunluk_birlestir(df, mum) if aralik == "1d" else df


def fiyat_cizgisi(html):
    """Mum serisine ince, kesikli mavi 'Son' çizgisi ekler ve trend tarayıcı kaydını hesaba göre düzeltir."""
    html = trend_kullanici.tarayici_duzelt(html)
    fiyat = st.session_state.get("grafik_son")
    if fiyat is None:
        return html
    ek = ("cs.setData(D.candles);\ncs.applyOptions({lastValueVisible:false});\n"
          f"cs.createPriceLine({{price:{json.dumps(fiyat)},color:'#2563eb',lineWidth:1,lineStyle:2,"
          "axisLabelVisible:true,title:'Son'});")
    return html.replace("cs.setData(D.candles);", ek, 1)

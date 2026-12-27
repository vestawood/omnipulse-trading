import copy
import json
import os

APP_SURUM = "1.35"   # her yeni sürümde artır; proje_durum.md aynı numarayı taşır


def tr_s(x, d=0, isaret=False):
    """Türkçe sayı biçimi (v1.28): binlik ayıracı nokta, ondalık virgül (1.976 · 1.345,67)."""
    s_ = f"{x:+,.{d}f}" if isaret else f"{x:,.{d}f}"
    return s_.replace(",", "X").replace(".", ",").replace("X", ".")


from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf

import analiz as A

st.set_page_config(page_title="BIST ORB Paneli", layout="wide")

# --------------------------------------------------------------- şifre kilidi (yalnızca Streamlit Cloud'da)
try:
    _secrets_has_app_password = "APP_PASSWORD" in st.secrets
except Exception:
    _secrets_has_app_password = False

if _secrets_has_app_password:
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if not st.session_state["authenticated"]:
        st.title("🔐 Giriş")
        pwd = st.text_input("Şifre girin:", type="password")
        if st.button("Giriş yap"):
            if pwd == st.secrets["APP_PASSWORD"]:
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("Hatalı şifre.")
        st.stop()

@st.cache_resource
def trend_sunucu_baslat():
    """v1.18: trend çizgileri için yerel kayıt sunucusu (127.0.0.1:TREND_PORT). Grafik (iframe) buraya yazar, çizgiler
    trend_cizgileri.json'da kalır; hisse/sekme değişse, sayfa yenilense, tarayıcı değişse de kaybolmaz."""
    import re as _re
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    kilit = threading.Lock()

    class H(BaseHTTPRequestHandler):
        def _ust(self, kod=200):
            self.send_response(kod)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Content-Type", "application/json")

        def _kod(self):
            m = _re.fullmatch(r"/trend/([A-Za-z0-9._-]{1,20})", self.path.split("?")[0])
            return m.group(1) if m else None

        def do_OPTIONS(self):
            self._ust(204); self.send_header("Content-Length", "0"); self.end_headers()

        def do_GET(self):
            k = self._kod()
            if not k:
                self._ust(404); self.end_headers(); return
            with kilit:
                veri = json.dumps(A.trend_oku(k)).encode()
            self._ust(); self.send_header("Content-Length", str(len(veri))); self.end_headers(); self.wfile.write(veri)

        def do_POST(self):
            k = self._kod()
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if not k or n > 200000:
                    raise ValueError("kod/boyut")
                govde = json.loads(self.rfile.read(n).decode("utf-8"))
                with kilit:
                    sayi = A.trend_yaz(k, govde)
                yanit = json.dumps({"ok": True, "n": sayi}).encode(); kod = 200
            except Exception as e_:
                yanit = json.dumps({"ok": False, "hata": str(e_)[:80]}).encode(); kod = 400
            self._ust(kod); self.send_header("Content-Length", str(len(yanit))); self.end_headers(); self.wfile.write(yanit)

        def log_message(self, *a):
            pass

    try:
        sunucu = ThreadingHTTPServer(("127.0.0.1", A.TREND_PORT), H)
    except OSError:
        return False                    # port dolu (başka bir kopya zaten sunuyor olabilir)
    threading.Thread(target=sunucu.serve_forever, daemon=True).start()
    return True


trend_sunucu_baslat()

# Portföy kayıtları app.py ile aynı klasörde saklanır (kalıcı; her işlemde .bak yedeği alınır)
PORTFOY_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfoy.json")
# İzleme listesi ve uyarı ayarları: uyari.py (Telegram uyarıları) aynı dosyaları kullanır
HISSELER_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hisseler.txt")
UYARI_AYAR_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uyari_ayar.json")

VARSAYILAN_LISTE = A.VARSAYILAN_LISTE
BIST_KODLARI = sorted(set("""
AEFES AGHOL AKBNK AKCNS AKENR AKFGY AKSA AKSEN ALARK ALBRK ALFAS ALGYO ALKIM ANHYT ANSGR ARCLK ARDYZ ASELS ASGYO ASTOR
ATAKP AYDEM BAGFS BERA BIENY BIMAS BIOEN BRSAN BRYAT BTCIM BUCIM CANTE CCOLA CEMTS CIMSA CLEBI CWENE DOAS DOHOL ECILC
ECZYT EGEEN EKGYO ENERY ENJSA ENKAI EREGL EUPWR EUREN FROTO GARAN GENIL GESAN GLYHO GSDHO GUBRF GWIND HALKB HEKTS ISCTR
ISDMR ISGYO ISMEN IZMDC KARSN KAYSE KCAER KCHOL KLSER KMPUR KONTR KONYA KORDS KOZAA KOZAL KRDMD KTLEV MAVI MGROS MIATK
ODAS OTKAR OYAKC PEKGY PETKM PGSUS QUAGR REEDR SAHOL SASA SDTTR SELEC SISE SKBNK SMRTG SNGYO SOKM TABGD TAVHL TCELL
THYAO TKFEN TKNSA TMSN TOASO TSKB TTKOM TTRAK TUKAS TUPRS TURSG ULKER VAKBN VESBE VESTL YEOTK YKBNK YYLGD ZOREN
""".split()))

if "hisse_listesi" not in st.session_state:
    _liste = None
    try:
        _liste = A.liste_yukle(HISSELER_YOLU)
        if _liste is None:                                   # ilk açılış: varsayılan listeyle hisseler.txt oluştur
            _liste = A.liste_kaydet(HISSELER_YOLU, VARSAYILAN_LISTE)
    except OSError:
        pass
    st.session_state.hisse_listesi = list(_liste) if _liste else list(VARSAYILAN_LISTE)


# ------------------------------------------------------------------- veri
@st.cache_data(ttl=300, show_spinner=False)
def veri_cek(sembol: str, period: str, interval: str) -> pd.DataFrame:
    kaynak_aralik = "1h" if interval == "4h" else interval
    df = A.yahoo_gecmis(sembol, period, kaynak_aralik, yf)
    if df.empty:
        return df
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    if interval == "4h":
        # BIST seansına hizalı: 10:00-14:00 ve 14:00-18:00
        df = df.resample("4h", offset="2h").agg(
            {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()
    return df


@st.cache_data(ttl=86400, show_spinner=False)
def temel_al(sembol: str) -> dict:
    try:
        return {} if A.emtia_mi(sembol) else dict(yf.Ticker(sembol + ".IS").info)
    except Exception:
        return {}


@st.cache_data(ttl=300, show_spinner=False)
def haber_al(kod: str):
    return A.haber_getir(kod)


def mevsim_notu(ar, ay_no=None):
    """Bu ay için tek satırlık mevsimsellik notu (yalnızca bilgi; kararı değiştirmez)."""
    if not ar or ar.get("m") is None or ar["m"].empty:
        return ""
    ay_no = ay_no or datetime.now(timezone(timedelta(hours=3))).month
    s = ar["m"][ar["m"]["ay_no"] == ay_no]
    if s.empty:
        return ""
    s = s.iloc[0]
    if s["Sonuç"] == "—":
        return ""
    return (f" 📅 Mevsim ({s['Ay']}): son {int(s['Yıl'])} yılın %{s['Yükselen yıl %']:.0f}'inde yükselmiş "
            f"(ort. %{s['Ort. getiri %']:+.1f}); {s['Sonuç']}. Yalnızca bilgi.")


def rsi14(kapanis: pd.Series) -> pd.Series:
    return A.rsi(kapanis)


@st.cache_data(ttl=21600, show_spinner=False)
def veri_uzun(sembol: str, isy: bool = True):
    """Alınabilen en eski günlük veri. Önce İş Yatırım (isy=True), olmazsa Yahoo 'max'. Döner: (df, kaynak_metni, isy_hata)."""
    isy_hata = ""
    if isy:
        d, bilgi = A.isy_gunluk(sembol)
        if d is not None:
            return d, bilgi, ""
        isy_hata = bilgi
    df = A.yahoo_gecmis(sembol, "max", "1d", yf)
    if df.empty:
        return df, "veri yok", isy_hata
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    return df, f"Yahoo: {len(df)} gün, {df.index[0].date()} → {df.index[-1].date()} ({len(df) / 250:.1f} yıl)", isy_hata


@st.cache_data(ttl=21600, show_spinner=False)
def arastirma_al(kod: str):
    """Hisse için alınabilen tüm geçmişte gösterge sınaması + mevsimsellik (BIST 100'e göre fazla getiriyle)."""
    dl, kaynak, isy_hata = veri_uzun(kod)
    if dl.empty:
        return None
    if "Endeks" in dl and dl["Endeks"].notna().sum() > 250:      # İş Yatırım yanıtı o günkü BIST 100'ü de verir
        xu = pd.DataFrame({"Close": dl["Endeks"].where(dl["Endeks"] > 0)}).dropna()
    else:
        xu, _, _ = veri_uzun("XU100", False)
    gt, goz = A.gosterge_arastir(dl)
    mt, kismi = A.mevsimsellik(dl, xu if not xu.empty else None)
    aylik = A._aylik_getiri(dl["Close"]).unstack("ay") * 100
    return {"g": gt, "goz": goz, "m": mt, "kismi": kismi, "aylik": aylik, "son": dl.index[-1].strftime("%d.%m.%Y"),
            "endeks_var": not xu.empty, "kaynak": kaynak, "isy_hata": isy_hata}


# ------------------------------------------------------------------ grafik
LW_URL = "https://cdn.jsdelivr.net/npm/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js"

HTML_SABLON = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
 body{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:#fff}
 .pane{position:relative;border-bottom:1px solid #e2e8f0}
 .lg{position:absolute;left:8px;top:4px;z-index:5;font-size:12px;color:#334155;pointer-events:none;
     background:rgba(255,255,255,.8);padding:1px 5px;border-radius:3px}
 #err{color:#b91c1c;font-size:13px;padding:8px}
 .tb{display:flex;flex-direction:column;height:62px;padding:1px 6px;box-sizing:border-box;border-bottom:1px solid #e2e8f0;
     font-size:12px;background:#f8fafc;overflow:hidden}
 .tr{display:flex;align-items:center;gap:6px;height:29px;overflow:hidden;white-space:nowrap}
 .sel{font-size:12px;height:24px;max-width:190px}
 .num{width:48px;font-size:12px;height:22px}
 .btn{font-size:12px;padding:3px 8px;border:1px solid #cbd5e1;border-radius:4px;background:#fff;cursor:pointer;white-space:nowrap}
 .btn:disabled{opacity:.45;cursor:default}
 .clr{width:28px;height:24px;padding:0;border:1px solid #cbd5e1;background:#fff}
 .lbl{color:#334155;white-space:nowrap}
 .hint{color:#64748b;margin-left:6px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
</style>
<script src="__LW__"></script></head><body>
<div id="err"></div>
<div id="wrap"></div>
<script>
(function(){
if(!window.LightweightCharts){document.getElementById('err').textContent='Grafik kütüphanesi yüklenemedi (internet bağlantısı gerekir).';return;}
var D=__DATA__, LW=LightweightCharts;
var W=function(){return document.body.clientWidth||900;};
function opts(h,showTime){return {width:W(),height:h,
 layout:{background:{type:'solid',color:'#ffffff'},textColor:'#1e293b'},
 grid:{vertLines:{color:'#f1f5f9'},horzLines:{color:'#f1f5f9'}},
 rightPriceScale:{borderColor:'#cbd5e1',minimumWidth:76},
 timeScale:{borderColor:'#cbd5e1',timeVisible:true,secondsVisible:false,visible:showTime,rightOffset:3},
 crosshair:{mode:0,vertLine:{color:'#475569',width:1,style:2,labelBackgroundColor:'#334155'},
            horzLine:{color:'#475569',width:1,style:2,labelBackgroundColor:'#334155'}}};}
var wrap=document.getElementById('wrap');
var bar=null;
if(D.trend){bar=document.createElement('div');bar.className='tb';wrap.appendChild(bar);}
function pane(h,showTime){
 var p=document.createElement('div');p.className='pane';
 var lg=document.createElement('div');lg.className='lg';
 var c=document.createElement('div');
 p.appendChild(lg);p.appendChild(c);wrap.appendChild(p);
 return {ch:LW.createChart(c,opts(h,showTime)),lg:lg};}
function L(ch,data,o){var s=ch.addLineSeries(Object.assign({priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,lineWidth:1},o));s.setData(data);return s;}
function PL(s,p,c,w,st,t,lab){s.createPriceLine({price:p,color:c,lineWidth:w,lineStyle:st,axisLabelVisible:lab,title:t});}
function band(ch,lo,hi,col){var b=ch.addBaselineSeries({baseValue:{type:'price',price:lo},topLineColor:'rgba(0,0,0,0)',
 topFillColor1:col,topFillColor2:col,bottomLineColor:'rgba(0,0,0,0)',bottomFillColor1:'rgba(0,0,0,0)',bottomFillColor2:'rgba(0,0,0,0)',
 lineWidth:1,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false});
 b.setData(D.times.map(function(t){return {time:t,value:hi};}));}
var P=D.panes||[], OV=D.ov||[];

/* --- fiyat bölmesi: mum, (açıksa) hacim ve açık çizgiler --- */
var p0=pane(D.h0,P.length===0), ch0=p0.ch;
if(D.bbzemin&&D.s.bbu&&D.s.bbl){   /* v1.30: Bollinger bant aralığı zemini: üst bant altı boyalı, alt bant altı zemin rengiyle örtülü */
 var _az={lineColor:'rgba(0,0,0,0)',lineWidth:1,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false};
 ch0.addAreaSeries(Object.assign({topColor:D.bbzemin,bottomColor:D.bbzemin},_az)).setData(D.s.bbu);
 ch0.addAreaSeries(Object.assign({topColor:'#ffffff',bottomColor:'#ffffff'},_az)).setData(D.s.bbl);
}
var cs=ch0.addCandlestickSeries({upColor:'#16a34a',downColor:'#dc2626',borderVisible:false,wickUpColor:'#16a34a',wickDownColor:'#dc2626',priceLineVisible:false});
cs.setData(D.candles);
if(D.vol){
 var vs=ch0.addHistogramSeries({priceFormat:{type:'volume'},priceScaleId:'vol',priceLineVisible:false,lastValueVisible:false});
 ch0.priceScale('vol').applyOptions({scaleMargins:{top:0.82,bottom:0}});
 vs.setData(D.vol);
}
ch0.priceScale('right').applyOptions({scaleMargins:{top:0.08,bottom:D.vol?0.22:0.06}});
OV.forEach(function(o){L(ch0,D.s[o.k],{color:o.renk,lineWidth:o.w});});
D.levels.forEach(function(l){PL(cs,l.p,l.c,l.w,l.s,l.t,true);});

/* --- açık göstergeler bölmeleri (CCI, RSI, Momentum): her biri kendi bölmesinde --- */
var charts=[ch0], mains=[cs], keys=['c'], lgs=[p0.lg], syncing=false;
P.forEach(function(pn,i){
 var pp=pane(pn.h,i===P.length-1);
 if(pn.band){band(pp.ch,pn.band[0],pn.band[1],pn.bandrenk);}
 var s=L(pp.ch,pn.data,{lineWidth:2,color:pn.renk,lastValueVisible:true,title:pn.title});
 pn.levels.forEach(function(l){PL(s,l.p,l.c,l.w,l.s,'',l.lab);});
 charts.push(pp.ch);mains.push(s);keys.push(pn.k);lgs.push(pp.lg);
});

/* --- elle çizilen trend çizgileri: yalnızca fiyat bölmesinde; tarayıcıda (localStorage) hisse bazında saklanır --- */
var TT=D.times, N=TT.length, GELECEK=0;
if(D.trend&&bar&&N>=2){
 var T=D.trend, depo=null, cizgiler=[], seriler={}, secili=null, mod=false, bekleyen=null, sonId=0, sonGelecek=0;
 var depolar=[];
 try{var d1=window.localStorage;d1.getItem('bist_trend_test');depolar.push(d1);}catch(e){}
 try{if(window.parent&&window.parent!==window){var d2=window.parent.localStorage;d2.getItem('bist_trend_test');depolar.push(d2);}}catch(e){}
 depo=depolar.length?depolar[0]:null;
 var HEX=/^#[0-9a-fA-F]{6}$/, GMAX=60, LIMIT=30;
 /* gelecek bölgenin zamanları: günlükte hafta sonu, gün içinde seans dışı (10:00-18:00) atlanır */
 var farklar=[];for(var fq=1;fq<N;fq++){farklar.push(TT[fq]-TT[fq-1]);}
 farklar.sort(function(a,b){return a-b;});
 var DT=farklar[Math.floor(farklar.length/2)]||60, gunluk=DT>=72000;
 var sonraki=function(t){
  var x=t+DT,d=new Date(x*1000),g=d.getUTCDay();
  if(gunluk){if(g===6)x+=172800;else if(g===0)x+=86400;return x;}
  var s=d.getUTCHours()+d.getUTCMinutes()/60;
  if(g===0||g===6||s<10||s>=18){
   var gun=Math.floor(x/86400)*86400;if(s>=18)gun+=86400;
   x=gun+36000;var g2=new Date(x*1000).getUTCDay();if(g2===6)x+=172800;else if(g2===0)x+=86400;
  }
  return x;};
 var TX=TT.slice(),ft=TT[N-1];
 for(var fk=0;fk<GMAX;fk++){ft=sonraki(ft);TX.push(ft);}
 var sayi=function(x){return typeof x==='number'&&isFinite(x);};
 var gecerli=function(c){return !!(c&&c.a&&c.b&&sayi(c.a.t)&&sayi(c.a.p)&&sayi(c.b.t)&&sayi(c.b.p)&&sayi(c.id)&&typeof c.renk==='string'&&HEX.test(c.renk));};
 /* eski kayıtlarda olmayan alanlar ayardaki varsayılanlarla tamamlanır */
 var duzelt=function(c){
  c.w=(c.w===1||c.w===2||c.w===3)?c.w:T.kalinlik;
  c.s=(c.s===0||c.s===1||c.s===2)?c.s:0;
  c.uzat=(typeof c.uzat==='boolean')?c.uzat:true;
  c.ileri=(sayi(c.ileri)&&c.ileri>=0&&c.ileri<=GMAX)?Math.round(c.ileri):T.ileri;
  c.sola=(typeof c.sola==='boolean')?c.sola:false;
  return c;};
 /* --- araç çubuğu: 1. satır çizim ayarları, 2. satır çizgi listesi ve silme --- */
 var satir=function(){var r=document.createElement('div');r.className='tr';bar.appendChild(r);return r;};
 var r1=satir(),r2=satir();
 var yaziEk=function(kap,m){var e=document.createElement('span');e.className='lbl';e.textContent=m;kap.appendChild(e);return e;};
 var dugme=function(kap,metin,ipucuYazi){var b=document.createElement('button');b.textContent=metin;b.className='btn';if(ipucuYazi)b.title=ipucuYazi;kap.appendChild(b);return b;};
 var secimKutusu=function(kap,secenekler,deger,baslik){
  var s=document.createElement('select');s.className='sel';s.title=baslik;
  secenekler.forEach(function(o){var op=document.createElement('option');op.value=o[0];op.textContent=o[1];s.appendChild(op);});
  s.value=String(deger);kap.appendChild(s);return s;};
 var onayKutusu=function(kap,metin,deger,baslik){
  var l=document.createElement('label');l.className='lbl';l.title=baslik;
  var i=document.createElement('input');i.type='checkbox';i.checked=deger;l.appendChild(i);
  var y=document.createElement('span');y.textContent=' '+metin;l.appendChild(y);kap.appendChild(l);return i;};
 var btnCiz=dugme(r1,'✏️ Trend çizgisi','İki muma tıklayarak trend çizgisi çiz');
 var renkKutu=document.createElement('input');renkKutu.type='color';renkKutu.value=T.renk;renkKutu.className='clr';renkKutu.title='Çizgi rengi';r1.appendChild(renkKutu);
 var kalinlikSec=secimKutusu(r1,[['1','1 px (ince)'],['2','2 px'],['3','3 px']],T.kalinlik,'Çizgi kalınlığı');
 var tipSec=secimKutusu(r1,[['0','Düz'],['2','Kesik'],['1','Noktalı']],0,'Çizgi tipi');
 var uzatKutu=onayKutusu(r1,'Sağa uzat',T.uzat,'Çizgiyi son muma kadar ve ötesine (gelecek bölgeye) uzat');
 var ileriKutu=document.createElement('input');ileriKutu.type='number';ileriKutu.min='0';ileriKutu.max=String(GMAX);ileriKutu.value=String(T.ileri);
 ileriKutu.className='num';ileriKutu.title='Son mumdan sonra kaç bar ileri uzasın';r1.appendChild(ileriKutu);
 yaziEk(r1,'bar ileri');
 var solaKutu=onayKutusu(r1,'Sola uzat',T.sola,'Çizgiyi grafiğin başına kadar uzat');
 yaziEk(r2,'Çizgiler:');
 var listeSec=secimKutusu(r2,[['','— çizgi seç —']],'','Çizilen çizgiler: seçince kalınlık/renk/uzatma değiştirilebilir');
 var btnSil=dugme(r2,'🗑 Seçili','Seçili çizgiyi sil');btnSil.disabled=true;
 var btnSon=dugme(r2,'↩ Son çizgiyi sil','En son çizilen çizgiyi sil');
 var btnHepsi=dugme(r2,'Tümünü sil','Tüm çizgileri sil');
 var btnEvet=dugme(r2,'Evet, hepsini sil');btnEvet.style.display='none';
 var btnVazgec=dugme(r2,'Vazgeç');btnVazgec.style.display='none';
 var hint=document.createElement('span');hint.className='hint';r2.appendChild(hint);
 var ipucu=function(m){hint.textContent=m;};
 var durum=document.createElement('span');durum.className='hint';durum.style.marginLeft='12px';durum.style.fontWeight='600';r1.appendChild(durum);
 var durumYaz=function(m,iyi){durum.textContent=m;durum.style.color=iyi?'#16a34a':'#dc2626';};
 window.addEventListener('error',function(e){try{ipucu('⚠ JS hatası: '+(e&&e.message?e.message:'?'));}catch(x){}});
 var onayIptal=function(){btnHepsi.style.display='';btnEvet.style.display='none';btnVazgec.style.display='none';};
 var yukle=function(){
  /* v1.17: her depodan okunur, en çok çizgisi olan alınır; çizgiler yalnızca sen silince/değiştirince gider */
  var en=null;
  if(Array.isArray(T.kayit)&&T.kayit.length){en=T.kayit.filter(gecerli).map(duzelt).slice(0,LIMIT);}   /* sunucu dosyası öncelikli */
  if(en===null)depolar.forEach(function(d){try{var r=JSON.parse(d.getItem(T.anahtar)||'[]');
   if(Array.isArray(r)){var l=r.filter(gecerli).map(duzelt).slice(0,LIMIT);if(en===null||l.length>en.length)en=l;}}catch(e){}});
  if(en)cizgiler=en;};
 var sunucuYaz=function(){
  try{fetch('http://127.0.0.1:'+T.port+'/trend/'+encodeURIComponent(T.kod),{method:'POST',keepalive:true,
   headers:{'Content-Type':'application/json'},body:JSON.stringify(cizgiler)})
   .then(function(r){return r.json();}).then(function(j){sunucuTamam=!!(j&&j.ok);
     if(sunucuTamam)durumYaz('Kayıt: dosya ✓ ('+j.n+' çizgi)',true);else durumYaz('Kayıt: dosya ✗ (yazılamadı)',false);})
   .catch(function(){sunucuTamam=false;durumYaz('Kayıt: dosya ✗ (sunucuya ulaşılamadı; tarayıcı yedeği)',false);});}
  catch(e){durumYaz('Kayıt: dosya ✗ ('+e.message+')',false);}};
 var sunucuYokla=function(){
  try{fetch('http://127.0.0.1:'+T.port+'/trend/'+encodeURIComponent(T.kod))
   .then(function(r){return r.json();}).then(function(j){durumYaz('Kayıt: dosya ✓ ('+(Array.isArray(j)?j.length:0)+' çizgi)',true);})
   .catch(function(){durumYaz('Kayıt: dosya ✗ (sunucuya ulaşılamadı; tarayıcı yedeği)',false);});}
  catch(e){durumYaz('Kayıt: dosya ✗ ('+e.message+')',false);}};
 var sunucuTamam=false;
 var kaydet=function(){
  sunucuYaz();
  if(!depolar.length)return;var js=JSON.stringify(cizgiler),kalan=[];
  depolar.forEach(function(d){try{d.setItem(T.anahtar,js);kalan.push(d);}catch(e){}});
  depolar=kalan;depo=depolar.length?depolar[0]:null;
  if(!depo)ipucu('⚠ Kayıt yapılamıyor: çizgiler yalnızca bu açılışta kalır.');};
 window.addEventListener('pagehide',function(){try{kaydet();}catch(e){}});
 /* zaman -> (kesirli) mum sırası; gelecek bölge de dahil */
 var idxOf=function(t){
  if(t<=TX[0])return (t-TX[0])/DT;
  if(t>=TX[TX.length-1])return TX.length-1+(t-TX[TX.length-1])/DT;
  var lo=0,hi=TX.length-1;
  while(hi-lo>1){var m=(lo+hi)>>1;if(TX[m]<=t)lo=m;else hi=m;}
  return lo+(t-TX[lo])/(TX[hi]-TX[lo]);};
 /* çizgi mum sırası (indeks) uzayında doğrudur; kayıtlı zaman başka zaman diliminde de en yakın muma oturur */
 var noktalar=function(c){
  var i1=idxOf(c.a.t),p1=c.a.p,i2=idxOf(c.b.t),p2=c.b.p,tmp;
  if(i1>i2){tmp=i1;i1=i2;i2=tmp;tmp=p1;p1=p2;p2=tmp;}
  if(i2-i1<1e-9)return {pts:[],bas:0,son:-1,i1:i1,i2:i2};
  var egim=(p2-p1)/(i2-i1),bas=c.sola?0:Math.max(0,Math.ceil(i1));
  var son=c.uzat?Math.min(TX.length-1,N-1+c.ileri):Math.min(N-1,Math.floor(i2)),pts=[];
  for(var i=bas;i<=son;i++){pts.push({time:TX[i],value:p1+egim*(i-i1)});}
  return {pts:pts,bas:bas,son:son,i1:i1,i2:i2};};
 var secenek=function(renk,w,stil){return {color:renk,lineWidth:w,lineStyle:stil,priceLineVisible:false,lastValueVisible:false,
   crosshairMarkerVisible:false,autoscaleInfoProvider:function(){return null;}};};     /* çizgi fiyat ölçeğini bozmasın */
 var onizleme=ch0.addLineSeries(secenek('#64748b',1,2));
 var seriOlustur=function(c){var s=ch0.addLineSeries(secenek(c.renk,c.w,c.s));s.setData(noktalar(c).pts);seriler[c.id]=s;};
 var seriGuncelle=function(c){var s=seriler[c.id];if(!s)return;s.applyOptions({color:c.renk,lineWidth:c.w,lineStyle:c.s});s.setData(noktalar(c).pts);};
 var cizgiBul=function(id){for(var i=0;i<cizgiler.length;i++){if(cizgiler[i].id===id)return cizgiler[i];}return null;};
 var etiketYaz=function(c){
  var f=function(x){var d=new Date(x.t*1000);return ('0'+d.getUTCDate()).slice(-2)+'.'+('0'+(d.getUTCMonth()+1)).slice(-2)+' '+x.p.toFixed(2);};
  var a=c.a.t<=c.b.t?c.a:c.b,b=c.a.t<=c.b.t?c.b:c.a;
  return (cizgiler.indexOf(c)+1)+') '+f(a)+' → '+f(b);};
 var listeYenile=function(){
  listeSec.innerHTML='';
  var o0=document.createElement('option');o0.value='';o0.textContent='— çizgi seç ('+cizgiler.length+') —';listeSec.appendChild(o0);
  cizgiler.forEach(function(c){var o=document.createElement('option');o.value=String(c.id);o.textContent=etiketYaz(c);listeSec.appendChild(o);});
  listeSec.value=(secili===null)?'':String(secili);};
 /* seçili çizginin iki ucu daire ile işaretlenir (kalınlığı değişmez) */
 var vurgula=function(){
  cizgiler.forEach(function(c){
   var s=seriler[c.id];if(!s)return;
   if(c.id===secili){
    var r=noktalar(c);
    if(r.pts.length){
     var a=Math.min(Math.max(Math.round(r.i1),r.bas),r.son),b=Math.min(Math.max(Math.round(r.i2),r.bas),r.son),m=[{time:TX[a],position:'inBar',color:c.renk,shape:'circle',size:2}];
     if(b!==a)m.push({time:TX[b],position:'inBar',color:c.renk,shape:'circle',size:2});
     s.setMarkers(m);
    }else{s.setMarkers([]);}
   }else{s.setMarkers([]);}
  });
  btnSil.disabled=(secili===null);listeYenile();};
 var gelecekGuncelle=function(){
  var m=0;cizgiler.forEach(function(c){if(c.uzat&&c.ileri>m)m=c.ileri;});
  GELECEK=m;if(m!==sonGelecek){sonGelecek=m;fit();}};          /* gelecek bölge görünür kalsın diye ölçek ayarlanır */
 var ayarlar=function(){return {w:Number(kalinlikSec.value),s:Number(tipSec.value),renk:renkKutu.value,uzat:uzatKutu.checked,
   ileri:Math.max(0,Math.min(GMAX,Math.round(Number(ileriKutu.value)||0))),sola:solaKutu.checked};};
 var kontrolleriDoldur=function(c){renkKutu.value=c.renk;kalinlikSec.value=String(c.w);tipSec.value=String(c.s);
  uzatKutu.checked=c.uzat;ileriKutu.value=String(c.ileri);solaKutu.checked=c.sola;};
 var sec=function(id){
  secili=id;onayIptal();
  var c=(id===null)?null:cizgiBul(id);
  if(c)kontrolleriDoldur(c);
  vurgula();};
 var mesafe=function(px,py,x1,y1,x2,y2){var dx=x2-x1,dy=y2-y1,l=dx*dx+dy*dy,t=l?((px-x1)*dx+(py-y1)*dy)/l:0;t=Math.max(0,Math.min(1,t));
  return Math.hypot(px-(x1+t*dx),py-(y1+t*dy));};
 var enYakin=function(x,y){
  var en=null,enD=1e9;
  cizgiler.forEach(function(c){
   var pts=noktalar(c).pts;if(pts.length<2)return;
   var a=pts[0],b=pts[pts.length-1],ts=ch0.timeScale();
   var x1=ts.timeToCoordinate(a.time),x2=ts.timeToCoordinate(b.time),y1=cs.priceToCoordinate(a.value),y2=cs.priceToCoordinate(b.value);
   if(x1===null||x2===null||y1===null||y2===null)return;
   var d=mesafe(x,y,x1,y1,x2,y2);if(d<enD){enD=d;en=c;}});
  return {c:en,d:enD};};
 /* tıklanan mum ve fiyat; tepe/dibe 10 px yaklaşınca oraya yapışır (mıknatıs). Gelecek bölgeye tıklanamaz. */
 var sonImlec=null,onizKilit=false,sonOnizAnh='';
 var noktaAl=function(p){
  if(!p||p.time===undefined||p.time===null||!p.point)return null;
  if(p.time>TT[N-1])p={time:TT[N-1],point:p.point};
  var fiyat=cs.coordinateToPrice(p.point.y);if(fiyat===null||fiyat===undefined)return null;
  var k=D.candles[Math.round(idxOf(p.time))];
  if(k){[k.high,k.low].forEach(function(h){if(h!==null&&h!==undefined){var yy=cs.priceToCoordinate(h);if(yy!==null&&Math.abs(yy-p.point.y)<=10)fiyat=h;}});}
  return {t:p.time,p:fiyat};};
 var modDegistir=function(ac){
  mod=ac;bekleyen=null;sonOnizAnh='';onizleme.setData([]);onayIptal();
  btnCiz.textContent=ac?'✏️ Çiziliyor… (ESC: iptal)':'✏️ Trend çizgisi';
  ipucu(ac?'1. noktayı tıkla (tepe/dip yakınında mıknatıs çalışır)':'');};
 var sil=function(id){var s=seriler[id];if(s){ch0.removeSeries(s);delete seriler[id];}cizgiler=cizgiler.filter(function(c){return c.id!==id;});};
 var degistiGuncelle=function(){
  if(secili===null)return;var c=cizgiBul(secili);if(!c)return;
  var a=ayarlar();c.renk=a.renk;c.w=a.w;c.s=a.s;c.uzat=a.uzat;c.ileri=a.ileri;c.sola=a.sola;
  seriGuncelle(c);vurgula();gelecekGuncelle();kaydet();};
 [renkKutu,kalinlikSec,tipSec,uzatKutu,ileriKutu,solaKutu].forEach(function(e){e.onchange=degistiGuncelle;});
 btnCiz.onclick=function(){modDegistir(!mod);};
 listeSec.onchange=function(){var v=listeSec.value;sec(v===''?null:Number(v));if(v!=='')ipucu('Seçildi: '+etiketYaz(cizgiBul(Number(v))));};
 btnSil.onclick=function(){
  if(mod)modDegistir(false);
  if(secili===null){ipucu('Önce listeden ya da grafikten bir çizgi seç');return;}sil(secili);secili=null;kaydet();vurgula();gelecekGuncelle();ipucu('Çizgi silindi');};
 btnSon.onclick=function(){
  if(mod)modDegistir(false);
  if(!cizgiler.length){ipucu('Silinecek çizgi yok');return;}var id=cizgiler[cizgiler.length-1].id;sil(id);if(secili===id)secili=null;kaydet();vurgula();gelecekGuncelle();ipucu('Son çizgi silindi');};
 btnHepsi.onclick=function(){
  if(mod)modDegistir(false);
  if(!cizgiler.length){ipucu('Silinecek çizgi yok');return;}
  btnHepsi.style.display='none';btnEvet.style.display='';btnVazgec.style.display='';ipucu(cizgiler.length+' çizginin hepsi silinecek: emin misin?');};
 btnEvet.onclick=function(){
  cizgiler.forEach(function(c){if(seriler[c.id])ch0.removeSeries(seriler[c.id]);});
  seriler={};cizgiler=[];secili=null;onayIptal();kaydet();vurgula();gelecekGuncelle();ipucu('Tüm çizgiler silindi');};
 btnVazgec.onclick=function(){onayIptal();ipucu('');};
 ch0.subscribeClick(function(p){
  if(mod){
   try{
   var n=noktaAl(p)||sonImlec;
   if(!n){ipucu('Tık algılandı ama konum alınamadı: farklı bir muma tıkla');return;}
   if(!bekleyen){bekleyen=n;ipucu('2. noktayı tıkla');return;}
   if(Math.round(idxOf(n.t))===Math.round(idxOf(bekleyen.t))){ipucu('İkinci nokta için farklı bir muma tıkla');return;}
   if(cizgiler.length>=LIMIT){modDegistir(false);ipucu('En fazla '+LIMIT+' çizgi çizilebilir');return;}
   var a=ayarlar(),c={id:++sonId,a:bekleyen,b:n,renk:a.renk,w:a.w,s:a.s,uzat:a.uzat,ileri:a.ileri,sola:a.sola};
   cizgiler.push(c);secili=c.id;kaydet();                 /* önce kaydet: çizim/arayüz hatası kaydı engellemesin */
   try{seriOlustur(c);}catch(e1){ipucu('⚠ Çizgi kaydedildi ama çizilemedi: '+e1.message);}
   try{modDegistir(false);vurgula();gelecekGuncelle();}catch(e2){}
   ipucu('Çizgi eklendi ('+cizgiler.length+' çizgi)');
   }catch(e){ipucu('⚠ Çizgi eklenemedi: '+(e&&e.message?e.message:e));}
   return;}
  if(!p||!p.point)return;
  var bulunan=null,uzak=null;
  if(p.hoveredSeries){cizgiler.forEach(function(c){if(seriler[c.id]===p.hoveredSeries)bulunan=c;});}     /* kütüphanenin kendi isabet tespiti */
  if(!bulunan){var h=enYakin(p.point.x,p.point.y);uzak=h.d;if(h.c&&h.d<=12)bulunan=h.c;}
  sec(bulunan?bulunan.id:null);
  if(bulunan)ipucu('Seçildi: '+etiketYaz(bulunan));
  else if(cizgiler.length)ipucu('Çizgi bulunamadı'+(uzak!==null&&uzak<1e8?' (en yakın '+Math.round(uzak)+' px uzakta; 12 px içine tıkla)':'')+'. Listeden de seçebilirsin.');
  else ipucu('');});
 ch0.subscribeCrosshairMove(function(p){
  if(!mod||!bekleyen)return;
  var n=noktaAl(p);if(!n)return;sonImlec=n;
  if(onizKilit)return;                                   /* setData imleç olayını yeniden tetikler: sonsuz döngüyü kes */
  var anh=n.t+'|'+Math.round(n.p*1e4);if(anh===sonOnizAnh)return;sonOnizAnh=anh;
  onizKilit=true;
  try{var a=ayarlar();onizleme.setData(noktalar({a:bekleyen,b:n,uzat:a.uzat,ileri:a.ileri,sola:a.sola}).pts);}
  finally{onizKilit=false;}});
 document.addEventListener('keydown',function(e){
  if(!e)return;
  if(e.key==='Escape'&&mod){modDegistir(false);}
  else if((e.key==='Delete'||e.key==='Backspace')&&!mod&&secili!==null&&!(e.target&&/INPUT|SELECT|TEXTAREA/.test(e.target.tagName||''))){
   e.preventDefault();btnSil.onclick();}});
 yukle();sunucuYokla();
 if(cizgiler.length&&!(Array.isArray(T.kayit)&&T.kayit.length))sunucuYaz();   /* eski tarayıcı kayıtlarını dosyaya taşı */
 cizgiler.forEach(function(c){if(c.id>sonId)sonId=c.id;seriOlustur(c);});
 vurgula();gelecekGuncelle();
 if(!depo)ipucu('⚠ Tarayıcı kaydı kapalı: çizgiler yalnızca bu açılışta kalır.');
}

/* --- etiketler ve senkronizasyon: zaman ekseni + dikey işaretleyici --- */
function fv(v){if(v===null||v===undefined||isNaN(v))return '–';v=Number(v);if(v>=1e6)return (v/1e6).toFixed(2)+' Mn';if(v>=1e3)return (v/1e3).toFixed(1)+' Bin';return String(Math.round(v));}
function f(v,d){if(v===null||v===undefined||isNaN(v))return '–';return Number(v).toFixed(d===undefined?2:d);}
function tzy(t){var d=new Date(Number(t)*1000);if(isNaN(d.getTime()))return '';var z=function(x){return (x<10?'0':'')+x;};
 var s=z(d.getUTCDate())+'.'+z(d.getUTCMonth()+1)+'.'+d.getUTCFullYear();
 if(d.getUTCHours()||d.getUTCMinutes())s+=' '+z(d.getUTCHours())+':'+z(d.getUTCMinutes());return s;}
var ZE=document.createElement('div');ZE.style.cssText='position:absolute;top:0;left:0;z-index:9;pointer-events:none;display:none;background:#131722;color:#fff;font:600 11px -apple-system,Segoe UI,Roboto,Arial,sans-serif;padding:2px 6px;border-radius:3px;white-space:nowrap';
function zEtiket(kap,p){if(!p||!p.point||p.time===undefined||p.time===null){ZE.style.display='none';return;}
 ZE.textContent=tzy(p.time);ZE.style.display='block';var w=ZE.offsetWidth,W_=kap.clientWidth,x=p.point.x-w/2;
 ZE.style.left=Math.max(0,Math.min(W_-w-60,x))+'px';}
function legend(t){
 var tk=(t===null||t===undefined)?D.last:t, q=D.legend[tk]; if(!q)return;
 var h='<span style="color:#475569"><b>'+tzy(tk)+'</b></span> &nbsp;A '+f(q.o)+' Y '+f(q.h)+' D '+f(q.l)+' K <b>'+f(q.c)+'</b>', gr=null;
 OV.forEach(function(o){
  if(!o.leg)return;
  h+=(o.g!==gr?' &nbsp; ':' '); gr=o.g;
  h+='<span style="color:'+o.yazi+'">'+o.ad+' '+f(q[o.k])+'</span>';
  if(o.pb){h+=' &nbsp; %B <b>'+f(q.pctb)+'</b>';}
 });
 if(D.vol){h+=' &nbsp; <span style="color:#64748b">Hacim <b>'+fv(q.v)+'</b>'+(q.rv===null||q.rv===undefined?'':' (ort. ×'+f(q.rv)+')')+'</span>';}
 if(q.cn){h+=' &nbsp;<span style="color:#7c3aed">● canlı mum (elle girilen)</span>';}
 lgs[0].innerHTML=h;
 P.forEach(function(pn,i){
  var v=q[pn.k], col=pn.yazi, yok=(v===null||v===undefined);
  if(pn.k==='cci'){col=yok?'#64748b':(v>D.esik?'#ef4444':(v<-D.esik?'#16a34a':pn.renk));}
  if(pn.k==='mom'){col=yok?'#64748b':(v>=0?'#16a34a':'#dc2626');}
  lgs[i+1].innerHTML=pn.ad+': <b style="color:'+col+'">'+f(v,pn.dec)+'</b> &nbsp;<span style="color:#64748b">'+pn.not+'</span>';
 });
}
var _wrap=document.getElementById('wrap');_wrap.style.position='relative';_wrap.appendChild(ZE);
charts.forEach(function(c,i){
 c.timeScale().subscribeVisibleLogicalRangeChange(function(r){
  if(syncing||!r)return; syncing=true;
  charts.forEach(function(o,j){if(j!==i)o.timeScale().setVisibleLogicalRange(r);});
  syncing=false;});
 c.subscribeCrosshairMove(function(p){
  if(syncing)return; zEtiket(_wrap,p); syncing=true;
  charts.forEach(function(o,j){
   if(j===i)return;
   var q=p.time?D.lookup[p.time]:null, v=q?q[keys[j]]:null;
   if(v!==null&&v!==undefined){o.setCrosshairPosition(v,p.time,mains[j]);}else{o.clearCrosshairPosition();}
  });
  legend(p.time||null); syncing=false;});
});
var N=D.times.length;
function fit(){syncing=true;charts.forEach(function(c){c.timeScale().setVisibleLogicalRange({from:-0.5,to:N+(GELECEK>0?GELECEK+2:2.5)});});syncing=false;}
fit(); setTimeout(fit,60); setTimeout(fit,400);
legend(null);
window.addEventListener('resize',function(){charts.forEach(function(c){c.applyOptions({width:W()});});fit();});
})();
</script></body></html>"""


HTML_PLAN = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
 body{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:#fff}
 .pane{position:relative}
 .lg{position:absolute;left:8px;top:4px;z-index:5;font-size:12px;color:#334155;pointer-events:none;
     background:rgba(255,255,255,.85);padding:2px 6px;border-radius:3px;line-height:1.5}
 #err{color:#b91c1c;font-size:13px;padding:8px}
</style>
<script src="__LW__"></script></head><body>
<div id="err"></div>
<div class="pane"><div class="lg" id="lg"></div><div id="c"></div></div>
<script>
(function(){
if(!window.LightweightCharts){document.getElementById('err').textContent='Grafik kütüphanesi yüklenemedi (internet bağlantısı gerekir).';return;}
var D=__DATA__, LW=LightweightCharts;
var W=function(){return document.body.clientWidth||900;};
var ch=LW.createChart(document.getElementById('c'),{width:W(),height:D.h,
 layout:{background:{type:'solid',color:'#ffffff'},textColor:'#1e293b'},
 grid:{vertLines:{color:'#f1f5f9'},horzLines:{color:'#f1f5f9'}},
 rightPriceScale:{borderColor:'#cbd5e1',minimumWidth:76,scaleMargins:{top:0.08,bottom:0.22}},
 timeScale:{borderColor:'#cbd5e1',timeVisible:true,secondsVisible:false,rightOffset:4},
 crosshair:{mode:0,vertLine:{color:'#475569',width:1,style:2,labelBackgroundColor:'#334155'},
            horzLine:{color:'#475569',width:1,style:2,labelBackgroundColor:'#334155'}}});
function band(lo,hi,col){var b=ch.addBaselineSeries({baseValue:{type:'price',price:lo},topLineColor:'rgba(0,0,0,0)',
 topFillColor1:col,topFillColor2:col,bottomLineColor:'rgba(0,0,0,0)',bottomFillColor1:'rgba(0,0,0,0)',bottomFillColor2:'rgba(0,0,0,0)',
 lineWidth:1,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false});
 b.setData(D.times.map(function(t){return {time:t,value:hi};}));}
band(D.stop,D.giris,'rgba(220,38,38,0.10)');      /* risk bölgesi */
band(D.giris,D.hedef,'rgba(22,163,74,0.10)');     /* ödül bölgesi */
var cs=ch.addCandlestickSeries({upColor:'#16a34a',downColor:'#dc2626',borderVisible:false,wickUpColor:'#16a34a',
 wickDownColor:'#dc2626',priceLineVisible:false,lastValueVisible:false});
cs.setData(D.candles);
var vs=ch.addHistogramSeries({priceFormat:{type:'volume'},priceScaleId:'vol',priceLineVisible:false,lastValueVisible:false});
ch.priceScale('vol').applyOptions({scaleMargins:{top:0.82,bottom:0}});
vs.setData(D.vol);
if(D.vwap){var v=ch.addLineSeries({color:'#f97316',lineWidth:2,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false});v.setData(D.vwap);}
function PL(p,c,w,st,t,lab){cs.createPriceLine({price:p,color:c,lineWidth:w,lineStyle:st,axisLabelVisible:lab,title:t});}
PL(D.hedef,'#16a34a',1,2,'Hedef',true); PL(D.giris,'#16a34a',1,0,'Giriş',true); PL(D.stop,'#dc2626',1,2,'Stop',true);
if(D.canli!==null&&D.canli!==undefined){PL(D.canli,'#7c3aed',1,0,'Canlı',true);}
PL(D.orh,'#94a3b8',1,3,'',false); PL(D.orl,'#94a3b8',1,3,'',false);   /* OR aralığı: etiketsiz ince çizgi */
function fv(v){if(v===null||v===undefined||isNaN(v))return '–';v=Number(v);if(v>=1e6)return (v/1e6).toFixed(2)+' Mn';if(v>=1e3)return (v/1e3).toFixed(1)+' Bin';return String(Math.round(v));}
function f(v){return (v===null||v===undefined)?'–':Number(v).toFixed(2);}
function tzy(t){var d=new Date(Number(t)*1000);if(isNaN(d.getTime()))return '';var z=function(x){return (x<10?'0':'')+x;};
 var s=z(d.getUTCDate())+'.'+z(d.getUTCMonth()+1)+'.'+d.getUTCFullYear();
 if(d.getUTCHours()||d.getUTCMinutes())s+=' '+z(d.getUTCHours())+':'+z(d.getUTCMinutes());return s;}
var ZE=document.createElement('div');ZE.style.cssText='position:absolute;top:0;left:0;z-index:9;pointer-events:none;display:none;background:#131722;color:#fff;font:600 11px -apple-system,Segoe UI,Roboto,Arial,sans-serif;padding:2px 6px;border-radius:3px;white-space:nowrap';
function zEtiket(kap,p){if(!p||!p.point||p.time===undefined||p.time===null){ZE.style.display='none';return;}
 ZE.textContent=tzy(p.time);ZE.style.display='block';var w=ZE.offsetWidth,W_=kap.clientWidth,x=p.point.x-w/2;
 ZE.style.left=Math.max(0,Math.min(W_-w-60,x))+'px';}
function legend(t){
 var tk=(t===null||t===undefined)?D.last:t, q=D.legend[tk]; if(!q)return;
 document.getElementById('lg').innerHTML='<span style="color:#475569"><b>'+tzy(tk)+'</b></span> &nbsp;A '+f(q.o)+' Y '+f(q.h)+' D '+f(q.l)+' K <b>'+f(q.c)+'</b>'+
  (q.vw!==null&&q.vw!==undefined?' &nbsp;<span style="color:#f97316">VWAP '+f(q.vw)+'</span>':'')+
  ' &nbsp;<span style="color:#64748b">Hacim <b>'+fv(q.v)+'</b></span>'+(q.cn?' &nbsp;<span style="color:#7c3aed">● canlı mum (elle girilen)</span>':'')+'<br>'+
  (D.canli!==null&&D.canli!==undefined?'<span style="color:#7c3aed">Canlı '+f(D.canli)+'</span> · ':'')+'<span style="color:#16a34a">Hedef '+f(D.hedef)+'</span> · <span style="color:#16a34a">Giriş '+f(D.giris)+'</span> · '+
  '<span style="color:#dc2626">Stop '+f(D.stop)+'</span> · <span style="color:#64748b">OR tavan '+f(D.orh)+' / taban '+f(D.orl)+' (noktalı gri çizgiler)</span>';
}
var _pane=document.querySelector('.pane');_pane.appendChild(ZE);
ch.subscribeCrosshairMove(function(p){zEtiket(_pane,p);legend(p.time||null);});
function fit(){var N=D.times.length;ch.timeScale().setVisibleLogicalRange({from:Math.max(-0.5,N-D.bar),to:N+3.5});}
fit(); setTimeout(fit,60); setTimeout(fit,400); legend(null);
window.addEventListener('resize',function(){ch.applyOptions({width:W()});fit();});
})();
</script></body></html>"""


def canli_mum_ekle(df, canli, zaman_str):
    """Elle girilen canlı fiyatı 5 dk veriye tek bir 'canlı' mum olarak ekler (yalnızca grafik içindir).
    - zaman_str ("SS:DD") 5 dk'ya aşağı yuvarlanır; seans dışıysa veya Yahoo'nun son mumundan ESKİYSE mum eklenmez.
    - Yahoo'nun son mumuyla aynı 5 dk'lıksa: o mumun kapanışı canlı fiyata çekilir, high/low genişler.
    - Yahoo'nun son mumundan sonraysa: yeni mum (açılış = Yahoo son kapanış, kapanış = canlı fiyat, hacim 0).
    Döner: (df, canli_mumun_zamani | None). Gerçek mum değildir; plan hesabına girmez."""
    try:
        hh, mm = (int(x) for x in zaman_str.split(":"))
    except Exception:
        return df, None
    mm -= mm % 5
    if not "10:00" <= f"{hh:02d}:{mm:02d}" <= "17:55":
        return df, None
    son = df.index[-1]
    yeni = son.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if yeni < son:
        return df, None
    d2 = df.copy()
    if yeni == son:
        d2.loc[son, "Close"] = canli
        d2.loc[son, "High"] = max(float(d2.loc[son, "High"]), canli)
        d2.loc[son, "Low"] = min(float(d2.loc[son, "Low"]), canli)
    else:
        ac = float(df["Close"].iloc[-1])
        d2.loc[yeni, ["Open", "High", "Low", "Close", "Volume"]] = [ac, max(ac, canli), min(ac, canli), canli, 0.0]
    return d2, yeni


def canli_mum_stili(mumlar, legend, canli_ts):
    """Canlı mumu mor renkle işaretler ve imleç etiketine 'canlı' notu ekler."""
    if canli_ts is None:
        return
    anahtar = int(canli_ts.timestamp()) + 10800
    for m_ in mumlar:
        if m_["time"] == anahtar:
            m_.update({"color": "#c4b5fd", "wickColor": "#7c3aed", "borderColor": "#7c3aed"})
    if str(anahtar) in legend:
        legend[str(anahtar)]["cn"] = True


def plan_grafik_ciz(df, giris, stop, hedef, or_high, or_low, vwap_goster=True, gorunen_bar=100,
                    canli=None, canli_ts=None):
    """Sade plan grafiği: mumlar + VWAP + OR aralığı + renkli risk (kırmızı) / ödül (yeşil) bölgesi.
    Etiketli sadece 3 çizgi var (Hedef, Giriş, Stop); son fiyat etiketi gösterilmez (üst üste bindirmesin)."""
    n = 150
    d = df.tail(n)
    zamanlar = [int(ts.timestamp()) + 10800 for ts in d.index]
    vw = A.vwap(df).tail(n) if vwap_goster else None

    def r(v):
        return None if pd.isna(v) else round(float(v), 2)

    mumlar = [{"time": t, "open": r(o), "high": r(h), "low": r(l), "close": r(c)}
              for t, o, h, l, c in zip(zamanlar, d["Open"], d["High"], d["Low"], d["Close"])]
    legend = {str(t): {"o": r(d["Open"].iloc[k]), "h": r(d["High"].iloc[k]), "l": r(d["Low"].iloc[k]),
                       "c": r(d["Close"].iloc[k]), "vw": r(vw.iloc[k]) if vw is not None else None,
                       "v": float(d["Volume"].iloc[k])}
              for k, t in enumerate(zamanlar)}
    vol_veri = [{"time": t, "value": float(v), "color": ("rgba(22,163,74,0.45)" if c_ >= o_ else "rgba(220,38,38,0.45)")}
                for t, v, c_, o_ in zip(zamanlar, d["Volume"], d["Close"], d["Open"])]
    canli_mum_stili(mumlar, legend, canli_ts)
    veri = {"times": zamanlar, "candles": mumlar, "canli": (float(canli) if canli else None), "vol": vol_veri, "legend": legend, "last": str(zamanlar[-1]),
            "vwap": ([({"time": t, "value": r(v)} if pd.notna(v) else {"time": t}) for t, v in zip(zamanlar, vw)]
                     if vw is not None else None),
            "giris": float(giris), "stop": float(stop), "hedef": float(hedef),
            "orh": float(or_high), "orl": float(or_low), "h": 470, "bar": gorunen_bar}
    html = HTML_PLAN.replace("__LW__", LW_URL).replace("__DATA__", json.dumps(veri))
    if hasattr(st, "iframe"):
        st.iframe(html, height=475)
    else:
        components.html(html, height=475)


def tv_grafik_ciz(df, key_adi, giris=None, stop=None, hedef=None, vwap_goster=False, canli=None, canli_ts=None, kod=None, n=150):
    """Fiyat grafiği: mum + AÇIK göstergeler (Bollinger, EMA, SMA, VWAP, hacim) ve AÇIK bölmeler (CCI, RSI, Momentum).
    Hangisinin görüneceği, uzunlukları ve renkleri kenar çubuğundaki 'Gösterge Ayarları'ndan gelir (gosterge_ayar.json).
    Her bölmenin kendi değer ekseni vardır; imleç hepsinde aynı günü gösterir."""
    veri, son = A.grafik_verisi(df, giris, stop, hedef, vwap_goster, canli, n=n, kod=kod)
    canli_mum_stili(veri["candles"], veri["legend"], canli_ts)
    html = HTML_SABLON.replace("__LW__", LW_URL).replace("__DATA__", json.dumps(veri))
    if hasattr(st, "iframe"):          # yeni Streamlit sürümleri
        st.iframe(html, height=veri["toplam_h"])
    else:                              # eski sürümler
        components.html(html, height=veri["toplam_h"])
    esik, parcalar = veri["esik"], []
    for pn in veri["panes"]:
        v = son[pn["k"]]
        if pn["k"] == "cci":
            parcalar.append(f"{pn['ad']} = **{v:.0f}** (+{esik} üstü kırmızı, −{esik} altı yeşil, arası mavi)")
        elif pn["k"] == "rsi":
            parcalar.append(f"{pn['ad']} = **{v:.0f}**")
        else:
            parcalar.append(f"{pn['ad']} = **{v:+.2f}**")
    if "pctb" in son:
        parcalar.append(f"%B = **{son['pctb']:.2f}** (0 = alt bant, 1 = üst bant)")
    if parcalar:
        st.caption("Son değerler: " + " · ".join(parcalar) + ". "
                   "İmleci grafikte gezdirince üstteki etiketler o günün değerlerini gösterir.")
    if veri.get("trend"):
        st.caption("Trend çizgisi: ✏️ düğmesine bas, iki muma tıkla (tepe/dibe yaklaşınca mıknatıs çalışır). Çizgiyi grafikten "
                   "tıklayarak ya da \"Çizgiler\" listesinden seçip kalınlık, renk ve uzatmayı değiştirebilir, 🗑 ile silebilirsin. "
                   "Çizgiler bu tarayıcıda hisse bazında saklanır.")


# --------------------------------------------------------------- gösterge ayar paneli
# (bölüm, başlık, sayısal alanlar [(alan, etiket, tür, adım)], renk alanları [(alan, etiket)]); sınırlar analiz.GOSTERGE_SINIR'dan
GOSTERGE_PANEL = [
    ("bollinger", "Bollinger", [("n", "Uzunluk", "int", 1), ("k", "Çarpan", "float", 0.1), ("zemin", "Zemin opaklığı % (0 = boyama yok)", "int", 5)],
     [("renk_ust", "Üst"), ("renk_orta", "Orta"), ("renk_alt", "Alt"), ("renk_zemin", "Zemin (bant aralığı)")]),
    ("ema_kisa", "Kısa EMA (üstel)", [("n", "Uzunluk", "int", 1)], [("renk", "Renk")]),
    ("ema_uzun", "Uzun EMA (üstel)", [("n", "Uzunluk", "int", 1)], [("renk", "Renk")]),
    ("sma_kisa", "Kısa SMA (aritmetik)", [("n", "Uzunluk", "int", 1)], [("renk", "Renk")]),
    ("sma_uzun", "Uzun SMA (aritmetik)", [("n", "Uzunluk", "int", 1)], [("renk", "Renk")]),
    ("vwap", "VWAP (gün içi)", [], [("renk", "Renk")]),
    ("hacim", "Hacim", [], []),
    ("cci", "CCI", [("n", "Uzunluk", "int", 1), ("esik", "Eşik (±)", "int", 5)], [("renk", "Renk")]),
    ("rsi", "RSI", [("n", "Uzunluk", "int", 1)], [("renk", "Renk")]),
    ("momentum", "Momentum", [("n", "Uzunluk", "int", 1)], [("renk", "Renk")]),
    ("trend", "Trend çizgisi aracı (elle çizilen)", [("kalinlik", "Kalınlık (px)", "int", 1), ("ileri", "İleri uzatma (bar)", "int", 1)],
     [("renk", "Yeni çizgi rengi")]),
]


def _gst_kaydet(hedef):
    """Doğrulayıp yazar; hesabı etkileyen değer değiştiyse önbelleği temizler. Döner: başarılı mı (v1.31)."""
    onceki = A.gosterge_hesap_imzasi()
    try:
        ok_, hat = A.gosterge_kaydet(hedef)
    except OSError as e_:
        ok_, hat = False, [f"gosterge_ayar.json yazılamadı ({e_})"]
    if ok_:
        if A.gosterge_hesap_imzasi() != onceki:
            st.cache_data.clear()
        st.session_state.pop("gst_hata", None)
    else:
        st.session_state["gst_hata"] = hat
    return ok_


def _gst_uygula(ad, alan, anahtar):
    """Tek bir ayar değişince anında kaydeder (v1.31)."""
    ayar = copy.deepcopy(A.gosterge_ayar())
    ayar[ad][alan] = st.session_state[anahtar]
    _gst_kaydet(ayar)


def _gst_toplu(mod):
    """mod: True/False = tümünü aç/kapat (trend aracı hariç); None = varsayılan. Kutular yeni anahtarla kurulur."""
    if mod is None:
        hedef = copy.deepcopy(A.GOSTERGE_VARSAYILAN)
    else:
        hedef = copy.deepcopy(A.gosterge_ayar())
        for ad_, *_ in GOSTERGE_PANEL:
            if ad_ != "trend":
                hedef[ad_]["goster"] = mod
    if _gst_kaydet(hedef):
        st.session_state["gstver"] = int(st.session_state.get("gstver", 0)) + 1


def gosterge_ayar_paneli():
    """Kenar çubuğu (v1.31): form yok; her kutu/renk değişince anında gosterge_ayar.json'a yazılır ve grafik yenilenir.
    'Görünür' kutusu YALNIZCA grafikten gizler; uzunluk/eşik kuralları da değiştirir."""
    mevcut = copy.deepcopy(A.gosterge_ayar())
    ver = int(st.session_state.get("gstver", 0))
    for h_ in A.gosterge_hatalari():
        st.warning(h_)
    for h_ in st.session_state.get("gst_hata", []):
        st.error(h_)
    st.caption("Her değişiklik anında kaydedilir. **Görünür** yalnızca grafikten gizler; AL/SAT kuralları, Telegram mesajları ve "
               "aday taraması kapalı göstergeyi yine kullanır. **Uzunluk/eşik** değişirse kurallar da değişir (EMA'lar, Bollinger, "
               "CCI, RSI). Sayı kutularında Enter'a basın.")
    with st.expander("📈 Göstergeleri aç/kapat, uzunluk ve renk", expanded=False):
        c1, c2, c3 = st.columns(3)
        c1.button("☐ Tümünü kapat", key=f"gst{ver}_hk", on_click=_gst_toplu, args=(False,))
        c2.button("☑ Tümünü aç", key=f"gst{ver}_ha", on_click=_gst_toplu, args=(True,))
        c3.button("↩️ Varsayılan", key=f"gst{ver}_vs", on_click=_gst_toplu, args=(None,))
        for ad, baslik, sayilar, renkler in GOSTERGE_PANEL:
            k = f"gst{ver}_{ad}_goster"
            st.checkbox(f"{baslik} görünür", value=bool(mevcut[ad]["goster"]), key=k,
                        on_change=_gst_uygula, args=(ad, "goster", k))
            if sayilar:
                for kol, (alan, etiket, tur, adim) in zip(st.columns(len(sayilar)), sayilar):
                    lo, hi = A.GOSTERGE_SINIR[(ad, alan)]
                    k = f"gst{ver}_{ad}_{alan}"
                    with kol:
                        if tur == "int":
                            st.number_input(etiket, min_value=int(lo), max_value=int(hi), value=int(mevcut[ad][alan]),
                                            step=int(adim), key=k, on_change=_gst_uygula, args=(ad, alan, k))
                        else:
                            st.number_input(etiket, min_value=float(lo), max_value=float(hi), value=float(mevcut[ad][alan]),
                                            step=float(adim), format="%.1f", key=k, on_change=_gst_uygula, args=(ad, alan, k))
            if renkler:
                for kol, (alan, etiket) in zip(st.columns(len(renkler)), renkler):
                    k = f"gst{ver}_{ad}_{alan}"
                    with kol:
                        st.color_picker(etiket, value=mevcut[ad][alan], key=k, on_change=_gst_uygula, args=(ad, alan, k))


def _kodlari_ekle():
    """Elle yazılan kodları (virgül/boşlukla ayrılmış) listeye ekler ve ilkini seçer (v1.35). Enter ile de çalışır."""
    ham = str(st.session_state.get("elle_kodlar", ""))
    eklenen, gecersiz = [], []
    for p_ in __import__("re").split(r"[,\s;]+", ham):
        if not p_:
            continue
        k_ = A.kod_temizle(p_)
        if k_ is None:
            gecersiz.append(p_)
        elif k_ not in st.session_state.hisse_listesi:
            st.session_state.hisse_listesi.insert(0, k_)
            eklenen.append(k_)
        elif k_ not in eklenen:
            eklenen.append(k_)
    if eklenen:
        st.session_state["secili_hisse"] = eklenen[0]
        try:
            A.liste_kaydet(HISSELER_YOLU, st.session_state.hisse_listesi)
        except OSError as e_:
            gecersiz.append(f"hisseler.txt yazılamadı: {e_}")
    st.session_state["ekle_mesaj"] = ("Eklendi/seçildi: " + ", ".join(eklenen) if eklenen else "Eklenen yok.") + (
        ("  Geçersiz: " + ", ".join(gecersiz)) if gecersiz else "")


# --------------------------------------------------------------- kenar çubuk
with st.sidebar:
    st.header("📋 İzleme Listeniz")
    secili_hisse = st.selectbox("Listeden Hisse Seçin:", st.session_state.hisse_listesi, key="secili_hisse")
    yeni_hisse = (st.selectbox("Listede Olmayan Hisse Ekle (yazarak ara, örn: MIATK):",
                               [k_ for k_ in BIST_KODLARI if k_ not in st.session_state.hisse_listesi],
                               index=None, accept_new_options=True, placeholder="Kod yazın: T, TH, THY...") or "").strip().upper()
    if st.button("➕ Listeye Ekle ve Seç") and yeni_hisse:
        temiz = A.kod_temizle(yeni_hisse)
        if temiz is None:
            st.warning("Geçersiz kod.")
        elif temiz not in st.session_state.hisse_listesi:
            st.session_state.hisse_listesi.insert(0, temiz)
            try:
                A.liste_kaydet(HISSELER_YOLU, st.session_state.hisse_listesi)
            except OSError as e_:
                st.warning(f"hisseler.txt yazılamadı ({e_}); liste yalnızca bu oturumda geçerli.")
            st.rerun()
        elif temiz is not None:
            st.rerun()
    with st.form("kod_ekle_formu", clear_on_submit=True):
        st.text_input("Kodu elle yazın (virgülle birden çok): XAUUSD, XAGUSD, XAUTRYG, XAGTRYG", key="elle_kodlar")
        st.form_submit_button("➕ Ekle", on_click=_kodlari_ekle)
    if st.session_state.get("ekle_mesaj"):
        st.info(st.session_state.pop("ekle_mesaj"))
    st.caption("Liste hisseler.txt dosyasına kaydedilir; Telegram uyarı programı (uyari.py) aynı listeyi izler.")

    st.markdown("---")
    st.header("💰 Kasa ve Risk")
    kasa = st.number_input("Toplam Kasanız (TL)", min_value=1000, value=100000, step=5000)
    risk_yuzde = st.slider("İşlem Başı Maksimum Risk (%)", 0.25, 5.0, 1.0, 0.25)
    max_kayip_tl = kasa * risk_yuzde / 100
    tek_hisse_yuzde = st.slider("Tek hisse en çok kasanın (%)", 5, 100, 25, 5,
                                help="Tek bir hisseye bağlanacak azami tutar (portföy yoğunlaşma sınırı).")
    gunluk_limit = st.slider("Günlük zarar limiti (kasa %)", 0.5, 10.0, 3.0, 0.5,
                             help="Bu kadar kaybettiğiniz gün işlemi bırakın (intikam işleminden kaçının).")
    otomatik_risk = st.checkbox("Piyasa oynaklığı yüksekse riski otomatik düşür", value=True)
    try:
        nabiz = A.piyasa_nabzi(veri_cek("XU100", "1y", "1d"))
    except Exception:
        nabiz = None
    risk_carpani = nabiz["carpan"] if (nabiz and otomatik_risk) else 1.0
    max_kayip_eff = max_kayip_tl * risk_carpani
    if nabiz:
        st.caption(f"📉 **BIST 100** {tr_s(nabiz['kapanis'], 0)} ({nabiz['gun']:+.2f}%) · 5 gün {nabiz['bes_gun']:+.1f}% · "
                   f"{nabiz['rejim']} (oran {nabiz['oynaklik_orani']}) · veri {nabiz['tarih']}")
    else:
        st.caption("📉 BIST 100 verisi alınamadı: risk çarpanı 1.0 kullanılıyor.")
    st.info(f"Stop'ta maksimum kayıp: **{tr_s(max_kayip_eff, 0)} TL**" +
            (f" (piyasa nabzı nedeniyle ×{risk_carpani:g})" if risk_carpani < 1 else ""))

    st.markdown("---")
    st.header("⚙️ Strateji Ayarları")
    stop_etiket = st.radio("Stop yeri", ["OR orta noktası", "OR tabanı", "OR tabanı − 0,5×ATR"],
                           help="OR = 10:00-10:15 aralığı. ATR payı, gün içi iğnelerle stop olmayı azaltmak içindir.")
    stop_kod = {"OR orta noktası": "or_orta", "OR tabanı": "or_alt", "OR tabanı − 0,5×ATR": "or_atr"}[stop_etiket]
    hedef_r = st.select_slider("Hedef (R katı)", options=[1.0, 1.5, 2.0, 3.0], value=1.5)
    son_giris = st.select_slider("En geç giriş saati", options=["11:00", "12:30", "14:00", "16:00"], value="14:00")
    min_rvol = st.slider("Giriş için min. hacim oranı (RVOL)", 0.0, 2.0, 1.2, 0.1,
                         help="Kırılımın ortalamanın üstünde hacimle gelmesi şartı (0 = kapalı). Düşük hacimli kırılım sahte olabilir.")
    be_sec = st.checkbox("+1R'de stop'u girişe çek", value=False,
                         help="Kâr korumalı çıkış. Seçiliyse geçmiş test de buna göre çalışır.")
    be_r = 1.0 if (be_sec and hedef_r > 1.0) else None
    maliyet_yuzde = st.number_input("Tek yön maliyet % (komisyon + kayma)", 0.0, 1.0, 0.05, 0.01,
                                    help="Kendi aracı kurum komisyonunuza göre güncelleyin.")
    ufuk_sec = st.radio("Yatırım ufku (eldeki hisse kararları)", ["Orta/uzun vade", "Kısa vade"], index=0, key="ufuk_sec",
                        help="Orta/uzun vade: geniş izleyen stop (22 gün zirvesi − 4×ATR), 50/200 günlük ortalama; tek günlük sinyaller "
                             "çıkış nedeni sayılmaz. Kısa vade: önceki 5 günün dibi stop, günlük SAT sinyali. Telegram uyarıları da bunu kullanır.")
    ufuk = "orta_uzun" if ufuk_sec == "Orta/uzun vade" else "kisa"
    try:      # Telegram uyarı programı kasa/risk ayarlarını buradan okur (uyari_ayar.json)
        A.ayar_guncelle(UYARI_AYAR_YOLU, kasa=int(kasa), risk_yuzde=float(risk_yuzde), tek_hisse_yuzde=int(tek_hisse_yuzde),
                        maliyet_yuzde=float(maliyet_yuzde), otomatik_risk=bool(otomatik_risk), ufuk=ufuk)
    except OSError:
        pass
    maliyet = maliyet_yuzde / 100
    haber_filtre = st.checkbox("Haber olumsuzsa girişi engelle", value=False,
                               help="Kelime sayma yöntemi kaba olduğu için varsayılan kapalı.")
    st.markdown("---")
    st.header("📈 Gösterge Ayarları")
    gosterge_ayar_paneli()
    if st.button("🔄 Verileri ve Haberleri Yenile"):
        st.cache_data.clear()

MAKS_FITIL = 0.5                       # üst fitil / mum aralığı bundan büyükse kırılım şüpheli
BT_KW = dict(rvol_esik=min_rvol, be_r=be_r, maks_fitil=MAKS_FITIL)

st.title(f"📊 {secili_hisse}: Açılış Aralığı (ORB) Kırılım Paneli")
st.caption(f"Sürüm v{APP_SURUM}")

df5 = veri_cek(secili_hisse, "60d", "5m")
if df5.empty or len(A.seans_filtrele(df5)) < 200:
    st.error(f"{secili_hisse} için yeterli 5 dakikalık veri alınamadı (Yahoo erişimi veya sembol).")
    st.stop()

tab_plan, tab_portfoy, tab_test, tab_grafik, tab_tarama, tab_arastirma, tab_v3 = st.tabs(
    ["🚀 Canlı Plan", "💼 Portföy", "📊 Geçmiş Test", "🕯️ Grafik", "🔍 Tarayıcı", "🔬 Araştırma", "🎯 v3 Tarama"])

# ===================================================================== PLAN
with tab_plan:
    or_bilgi = A.bugun_or(df5)
    son_fiyat = round(float(df5["Close"].iloc[-1]), 2)
    adim = A.fiyat_adimi(son_fiyat)
    tavan0 = round(or_bilgi["tavan"], 2) if or_bilgi else round(float(df5["High"].tail(10).max()), 2)
    taban0 = round(or_bilgi["taban"], 2) if or_bilgi else round(float(df5["Low"].tail(10).min()), 2)
    simdi = datetime.now(timezone.utc) + timedelta(hours=3)
    st.caption(f"📅 Son veri: {df5.index[-1]:%d.%m.%Y %H:%M}. Yahoo ~15 dk gecikmelidir; "
               f"gerçek kararda aracı kurum (Fiba) ekranındaki canlı fiyat, tavan ve tabanı aşağıdaki forma girin.")
    for uyari in A.veri_kalitesi(df5, simdi.replace(tzinfo=None)):
        st.warning("🧪 Veri kalitesi: " + uyari)
    if nabiz and (nabiz["carpan"] < 1 or nabiz["zayif"]):
        st.warning(f"📉 Piyasa nabzı zayıf: BIST 100 son 5 günün {nabiz['dusen_gun']}'inde düştü "
                   f"(5 günlük {nabiz['bes_gun']:+.1f}%, {nabiz['rejim']}). Endeks baskısında sağlam hisseler bile "
                   f"sürüklenir; pozisyon büyüklüğü ×{risk_carpani:g} ile küçültüldü.")
    saatler = [f"{h:02d}:{m:02d}" for h in range(10, 18) for m in (0, 15, 30, 45) if "10:15" <= f"{h:02d}:{m:02d}" <= "17:45"]
    simdi_str = f"{simdi:%H:%M}"
    varsayilan_saat = max([s for s in saatler if s <= simdi_str], default=saatler[0])

    # ---- hızlı giriş: aracı kurum ekranındaki değerleri tek formda gir (Enter veya Uygula ile tek seferde işlenir)
    def _tr(v):
        return f"{v:.2f}".replace(".", ",")            # ekranda Türkçe biçim (312,50)

    veri_gunu = f"{df5.index[-1]:%Y%m%d}"              # yeni işlem gününde alanlar otomatik Yahoo değerine döner

    def ks(ad):
        return f"gi_{ad}_{secili_hisse}_{veri_gunu}"

    for ad_, v_ in (("tavan", tavan0), ("taban", taban0), ("fiyat", son_fiyat)):
        if ks(ad_) not in st.session_state:
            st.session_state[ks(ad_)] = _tr(v_)

    def _yahoo_al():
        for ad2, v2 in (("tavan", tavan0), ("taban", taban0), ("fiyat", son_fiyat)):
            st.session_state[ks(ad2)] = _tr(v2)

    def _adim_ekle(yon):
        v3 = A.sayi_oku(st.session_state[ks("fiyat")]) or son_fiyat
        st.session_state[ks("fiyat")] = _tr(A.bir_adim(v3, yon))

    st.markdown("##### ✍️ Aracı kurum ekranından değerleri gir")
    with st.form(f"hizli_giris_{secili_hisse}", border=True):
        c1, c2, c3, c4 = st.columns(4)
        c1.text_input("10:00-10:15 Tavan (TL)", key=ks("tavan"))
        c2.text_input("10:00-10:15 Taban (TL)", key=ks("taban"))
        c3.text_input(f"{secili_hisse} Canlı Fiyat (TL)", key=ks("fiyat"))
        c4.selectbox("Saat (elle seçim)", saatler, index=saatler.index(varsayilan_saat), key="gi_saat_el")
        saat_oto = st.checkbox("Saati otomatik al (şu anki saat)", value=True, key="gi_saat_oto")
        b1, b2, b3, b4 = st.columns(4)
        b1.form_submit_button("✅ Uygula", type="primary")
        b2.form_submit_button("➖ 1 adım", on_click=_adim_ekle, args=(-1,),
                              help="Fiyatı bir fiyat adımı (tick) aşağı çeker.")
        b3.form_submit_button("➕ 1 adım", on_click=_adim_ekle, args=(1,),
                              help="Fiyatı bir fiyat adımı (tick) yukarı çıkarır.")
        b4.form_submit_button("↺ Yahoo değerleri", on_click=_yahoo_al,
                              help="Tavan, taban ve fiyatı Yahoo verisine geri döndürür.")

    tavan_g, taban_g, fiyat_g = (A.sayi_oku(st.session_state[ks(a_)]) for a_ in ("tavan", "taban", "fiyat"))
    hatali = [ad_ for ad_, v_ in (("Tavan", tavan_g), ("Taban", taban_g), ("Canlı fiyat", fiyat_g)) if v_ is None]
    if hatali:
        st.error(f"{', '.join(hatali)} okunamadı (örn. 312,50 veya 312.50 yazın): bu alan için Yahoo değeri kullanılıyor.")
    or_high = tavan_g or tavan0
    or_low = taban_g or taban0
    anlik = fiyat_g or son_fiyat
    adim = A.fiyat_adimi(or_high)
    saat_sec = varsayilan_saat if saat_oto else st.session_state["gi_saat_el"]
    slot = A.slot_hesapla(saat_sec)
    for u_ in A.girdi_kontrol(or_high, or_low, anlik, son_fiyat):
        st.warning("✍️ Giriş kontrolü: " + u_)
    st.caption(f"Plan şu değerlerle hesaplandı: tavan {or_high:.2f} · taban {or_low:.2f} · fiyat {anlik:.2f} TL · "
               f"saat {saat_sec}{' (otomatik)' if saat_oto else ''}. "
               f"Yahoo son fiyat {son_fiyat:.2f} (girdiğiniz değer {(anlik / son_fiyat - 1) * 100:+.2f}% fark).")

    # ---- plan hesabı
    kirilim = anlik > or_high
    atr5 = A.atr_son(df5) or 0.0
    stop_ham = {"or_orta": (or_high + or_low) / 2, "or_alt": or_low, "or_atr": or_low - 0.5 * atr5}[stop_kod]
    stop = A.tikle(stop_ham, "asagi")
    giris = round(anlik, 2) if kirilim else A.tikle(or_high + adim, "yukari")
    risk = round(giris - stop, 2)
    hedef = A.tikle(giris + hedef_r * risk, "asagi")
    efektif_risk = risk + maliyet * (giris + stop)            # stop'ta maliyet dahil gerçek kayıp/lot
    lot = int(min(max_kayip_eff // efektif_risk, kasa // giris, kasa * tek_hisse_yuzde / 100 // giris)) if risk > 0 else 0
    tutar = lot * giris
    r0 = or_high - stop
    kovalama = (giris - or_high) / r0 if r0 > 0 else 0.0

    vw = A.vwap(A.seans_filtrele(df5)).iloc[-1]
    rv = A.rvol(df5)
    trades, gun_say = A.orb_backtest(df5, stop_kod, hedef_r, son_giris, maliyet, **BT_KW)
    ob = A.ozet(trades, gun_say)
    sim = A.simulasyon(df5, giris, stop, hedef, slot, 10000, maliyet)
    haberler, haber_yorum, haber_puan = haber_al(secili_hisse)
    dd = veri_cek(secili_hisse, "2y", "1d")
    gun = A.gunluk_sinyal(dd)

    son_bar = A.seans_filtrele(df5).iloc[-1]
    bar_aralik = float(son_bar["High"] - son_bar["Low"])
    ust_fitil = float((son_bar["High"] - max(son_bar["Open"], son_bar["Close"])) / bar_aralik) if bar_aralik > 0 else 0.0

    kosullar = [
        ("Kırılım var (fiyat > OR tavanı)", bool(kirilim), True),
        ("Fiyat VWAP üstünde", bool(pd.notna(vw) and anlik > vw), True),
        ("Kovalama yok (giriş, tetikten en çok 0.5R uzakta)", bool(kovalama <= 0.5), True),
        (f"Giriş saati ≤ {son_giris}", saat_sec <= son_giris, True),
        ("Günlük bağlam: tepe dönüşü / trend bozulması yok", not (gun and gun["tetik"] == "SAT"), True),
        (f"Hacim teyidi (RVOL ≥ {min_rvol:g})" if min_rvol > 0 else "Hacim teyidi (kapalı)",
         bool(min_rvol <= 0 or (rv is not None and rv >= min_rvol)), min_rvol > 0),
        (f"Son mumda uzun üst fitil yok (≤ {MAKS_FITIL:g})", bool(ust_fitil <= MAKS_FITIL), False),
        ("Risk/Ödül ≥ 1.5", bool(hedef_r >= 1.5), False),
        ("Bu hissede geçmiş ORB testi pozitif", bool(ob and ob["ort_r"] > 0), False),
    ]
    kritik_ok = all(d for _, d, k in kosullar if k)
    destek = sum(d for _, d, k in kosullar if not k)

    if haber_filtre and haber_puan < 0:
        st.error(f"🛑 {secili_hisse}: haber akışı olumsuz, giriş engellendi.")
    elif kritik_ok and destek >= 2:
        st.success(f"✅ {secili_hisse}: GİRİŞ KOŞULLARI SAĞLANDI ({destek}/3 destek teyidi).")
    elif kritik_ok:
        st.warning(f"⚠️ Kritik koşullar tamam ama destek teyidi zayıf ({destek}/3): küçük lot veya bekle.")
    elif not kirilim:
        st.info(f"⏳ BEKLE: 5 dk mum kapanışı {or_high:.2f} TL üstünde olana kadar giriş yok "
                f"(fiyatın anlık değmesi yetmez). Tetik: {giris:.2f} TL.")
    else:
        st.warning("⚠️ Kırılım var ama kritik koşullardan biri eksik (aşağıdaki listeye bakın).")

    if gun:
        st.markdown(f"**Günlük bağlam:** {gun['etiket']}. {gun['aksiyon']}  \n"
                    f"<small>%B {gun['pctb']:.2f} · CCI({A.gosterge_ayar()['cci']['n']}) {gun['cci']:.0f} · RSI {gun['rsi']:.0f}</small>",
                    unsafe_allow_html=True)
    with st.expander("Koşul listesi", expanded=True):
        for ad, durum, kritik in kosullar:
            st.markdown(f"{'✅' if durum else '❌'} {ad} {'**(kritik)**' if kritik else '(destek)'}")
        if rv is not None:
            st.caption(f"RVOL: {rv:.2f}  |  VWAP: {vw:.2f}  |  Kovalama: {kovalama:.2f}R  |  Üst fitil oranı: {ust_fitil:.2f}")

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("🔵 Giriş" if kirilim else "🔵 Tetik (giriş)", f"{giris:.2f} TL",
              "canlı fiyat" if kirilim else "kırılım seviyesi", delta_color="off")
    m2.metric("🛑 Stop", f"{stop:.2f} TL", f"-{risk:.2f} TL/lot (%{risk / giris * 100:.2f})")
    m3.metric(f"🎯 Hedef ({hedef_r:g}R)", f"{hedef:.2f} TL", f"+{hedef - giris:.2f} TL/lot")
    m4.metric("📦 Lot", f"{lot} adet", f"Tutar: {tr_s(tutar, 0)} TL", delta_color="off")
    if ob:
        m5.metric("📊 Geçmiş ORB (bu hisse)", f"{ob['ort_r']:+.2f} R/işlem",
                  f"{ob['islem']} işlem, %{ob['kazanma']:.0f} kazanma", delta_color="off")
    else:
        m5.metric("📊 Geçmiş ORB", "veri yok")
    if sim:
        m6.metric("🎲 Sim: beklenen", f"{sim['beklenen_r']:+.2f} R",
                  f"Hedef %{sim['hedef_yuzde']} / Stop %{sim['stop_yuzde']} / Açık %{sim['acik_yuzde']}",
                  delta_color="off")

    if risk / giris * 100 < 0.2:
        st.warning("Stop çok yakın (%0.2'den az): maliyet ve kayma işlemi yer.")
    be_metin = (f"{giris + risk:.2f} (1R) görülünce stop girişe çekilir (geçmiş test de böyle çalıştı). " if be_r
                else f"İsteğe bağlı: {giris + risk:.2f} (1R) görülünce stop'u girişe çek (kenar çubuğundan açarsanız test edilir). ")
    st.markdown(
        f"**Çıkış planı:** Fiyat **{stop:.2f}** altına inerse hepsini sat. **{hedef:.2f}** gelirse sat. {be_metin}"
        f"Hâlâ açıksa 17:40'a kadar kapat (kapanış seansı fiyat riski).")
    lot1 = lot // 2
    n_stop = int(gunluk_limit // (risk_yuzde * risk_carpani)) if risk_yuzde * risk_carpani > 0 else 0
    st.caption(f"Kademeli giriş (isteğe bağlı): ilk {lot1} lot tetikte, kalan {lot - lot1} lot OR tavanı "
               f"{or_high:.2f} retest edilip üstünde tutunursa. · Günlük zarar limiti %{gunluk_limit:g}: "
               f"en fazla {n_stop} stop sonrası gün biter. · Tek hisse sınırı: kasanın %{tek_hisse_yuzde}.")
    if kirilim and kovalama > 0.5:
        st.info(f"Kırılım uzamış (kovalama {kovalama:.2f}R). Retest bekleyin: fiyat OR tavanı {or_high:.2f}'e geri "
                f"dönüp üstünde kapatırsa giriş; tavan altında kapanış = sahte kırılım. "
                f"'Geçmiş Test' sekmesinde retest girişinin geçmişi de ölçülür.")
    st.caption("Simülasyon, kırılım kuralının kâr ettirdiğini kanıtlamaz; sadece belirlenen stop/hedef mesafesinin "
               "kalan sürede görülme olasılığını verir. Kuralın geçmişte işe yarayıp yaramadığı 'Geçmiş Test' "
               "sekmesindedir.")

    st.markdown("---")
    periyot = st.radio("Grafik periyodu:", ["5 Dakikalık", "15 Dakikalık", "1 Saatlik", "4 Saatlik", "Günlük"],
                       horizontal=True, key="plan_periyot")
    pmap = {"5 Dakikalık": ("1mo", "5m"), "15 Dakikalık": ("10d", "15m"), "1 Saatlik": ("3mo", "1h"), "4 Saatlik": ("6mo", "4h"), "Günlük": ("1y", "1d")}
    p, i = pmap[periyot]
    if i == "1d":                                   # v1.22: günlük grafikte veri süresi seçilebilir (1/2/3 yıl)
        p = {"6 ay": "6mo", "1 yıl": "1y", "2 yıl": "2y", "3 yıl": "3y"}[st.radio("Günlük veri süresi:", ["6 ay", "1 yıl", "2 yıl", "3 yıl"], index=0,
                                                                   horizontal=True, key="plan_gun_sure")]
    df_g = veri_cek(secili_hisse, p, i)
    manuel_canli = fiyat_g is not None and round(float(fiyat_g), 2) != son_fiyat     # Yahoo'dan farklı bir fiyat yazıldıysa
    canli_fiyat, canli_ts = (round(float(fiyat_g), 2) if manuel_canli else None), None
    if manuel_canli and i == "5m" and not df_g.empty:
        df_g, canli_ts = canli_mum_ekle(df_g, canli_fiyat, simdi_str if saat_oto else saat_sec)
    gosterge = st.checkbox("Göstergeleri de göster (Bollinger, CCI, RSI)", value=False, key="plan_gosterge",
                           help="Kapalıyken sade plan grafiği görünür. Göstergeler 'Grafik' sekmesinde de var.")
    if not df_g.empty:
        if gosterge:
            st.caption("Hangi çizgilerin görüneceği, uzunlukları ve renkleri kenar çubuğundaki **Gösterge Ayarları**'ndan değişir "
                       "(Bollinger, EMA, SMA, VWAP, hacim; altta CCI, RSI, Momentum).")
            tv_grafik_ciz(df_g, f"tv_plan_{secili_hisse}_{i}_{p}", giris, stop, hedef, vwap_goster=i in ("5m", "15m", "1h"),
                          canli=canli_fiyat, canli_ts=canli_ts, kod=secili_hisse,
                          n=800 if i == "1d" else (300 if i == "15m" else 150))
        else:
            st.caption("🔴 risk bölgesi (giriş → stop) | 🟢 ödül bölgesi (giriş → hedef) | 🟠 VWAP | noktalı gri çizgiler: OR tavan/taban")
            plan_grafik_ciz(df_g, giris, stop, hedef, or_high, or_low, vwap_goster=i in ("5m", "15m", "1h"),
                            gorunen_bar=100 if i == "5m" else 60, canli=canli_fiyat, canli_ts=canli_ts)
        if canli_fiyat:
            if canli_ts is not None:
                st.caption(f"🟣 Canlı fiyat {canli_fiyat:.2f} (sizin girdiğiniz) çizgi olarak ve mor 'canlı mum' olarak eklendi. "
                           "Canlı mum gerçek bir mum değildir: açılışı Yahoo'nun son kapanışıdır, hacmi 0'dır; "
                           "Yahoo'nun son mumuna bitişik çizilir (aradaki 5 dk'lık boşluklar gösterilmez). "
                           "Göstergeler (VWAP, Bollinger, CCI, RSI) bu fiyatı da içerir. Plan hesabı zaten bu fiyatı kullanır.")
            elif i == "5m":
                st.caption(f"🟣 Canlı fiyat {canli_fiyat:.2f} çizgi olarak gösterildi. Seçili saat Yahoo'nun son mumundan eski "
                           "veya seans dışı olduğu için canlı mum eklenmedi.")
            else:
                st.caption(f"🟣 Canlı fiyat {canli_fiyat:.2f} çizgi olarak gösterildi (canlı mum yalnızca 5 dakikalık grafikte eklenir).")

    st.subheader(f"📰 {secili_hisse} Haberleri: {haber_yorum}")
    if haberler:
        for h in haberler:
            st.markdown(f"- **{h['Durum']}** ({h['Tarih']}): [{h['Başlık']}]({h['Link']})")
    else:
        st.write("Haber alınamadı veya yakın zamanlı başlık yok.")

    with st.expander("🧾 Temel analiz kontrolü (bilgi amaçlı, sinyali etkilemez)"):
        satir_t, bayrak_t = A.temel_ozet(temel_al(secili_hisse))
        if not satir_t:
            st.write("Yahoo bu hisse için temel veri vermedi. KAP'taki bilanço ve dipnotlara bakın.")
        else:
            st.dataframe(pd.DataFrame(satir_t, columns=["Metrik", "Değer"]), hide_index=True)
            for b_ in bayrak_t:
                st.warning(b_)
        st.caption("Yahoo'nun BIST temel verileri eksik, gecikmeli veya TMS 29 yüzünden çarpık olabilir. Tek çeyreğe değil "
                   "çeyreklik eğilime ve nakit akışına bakın; çarpanları sektör ve kendi geçmişiyle kıyaslayın. "
                   "Karar öncesi KAP (bilanço, dipnot, özel durum açıklamaları) ile teyit edin.")

# ================================================================== PORTFÖY
with tab_portfoy:
    st.subheader("💼 Portföy: maliyet, kâr/zarar ve pozisyon uyarıları")
    bugun_tr = (datetime.now(timezone.utc) + timedelta(hours=3)).date()
    try:
        pf = A.portfoy_yukle(PORTFOY_YOLU)
    except Exception as e_:
        st.error(f"portfoy.json okunamadı ({e_}). Veri kaybetmemek için portföy kapalı tutuldu: dosyayı elle düzeltin "
                 f"veya aynı klasördeki portfoy.json.bak yedeğini portfoy.json adıyla geri koyun.")
        pf = None

    if pf is not None:
        islemler, hedefler = pf["islemler"], pf["hedefler"]

        def pf_kaydet():
            A.portfoy_kaydet(PORTFOY_YOLU, {"islemler": islemler, "hedefler": hedefler})

        # ------------------------------------------------------------ işlem ekle
        with st.expander("➕ İşlem ekle (alış / satış)", expanded=not islemler):
            with st.form("pf_islem", clear_on_submit=True):
                f1, f2, f3, f4 = st.columns(4)
                kod_secenek = sorted(set(BIST_KODLARI) | set(st.session_state.hisse_listesi)
                                     | {t_["kod"] for t_ in islemler})
                kod_g = f1.selectbox("Hisse kodu (yazarak ara, örn. THYAO)", kod_secenek, index=None,
                                     accept_new_options=True, placeholder="Kod yazın: T, TH, THY...")
                kod_g = kod_g or ""
                yon_g = f2.radio("Yön", ["AL", "SAT"], horizontal=True)
                lot_g = f3.number_input("Lot", min_value=1, value=100, step=1)
                fiyat_g = f4.text_input("Fiyat (TL)", help="312,50 veya 312.50")
                g1, g2, g3, g4 = st.columns(4)
                tarih_g = g1.date_input("Tarih", value=bugun_tr)
                kom_g = g2.number_input("Komisyon + kayma % (tek yön)", 0.0, 2.0, float(maliyet_yuzde), 0.01)
                stop_g = g3.text_input("Stop (isteğe bağlı)", help="Bu hisse için sizin stop'unuz; boşsa önceki 5 günün dibi kullanılır.")
                hedef_g = g4.text_input("Hedef (isteğe bağlı)")
                gonder = st.form_submit_button("Kaydet", type="primary")
            if gonder:
                kod_t = kod_g.strip().upper().replace(".IS", "")
                fiyat_t = A.sayi_oku(fiyat_g)
                stop_t = A.sayi_oku(stop_g) if stop_g.strip() else None
                hedef_t = A.sayi_oku(hedef_g) if hedef_g.strip() else None
                hatalar = []
                if not kod_t:
                    hatalar.append("Hisse kodu boş.")
                if fiyat_t is None:
                    hatalar.append("Fiyat okunamadı (örn. 312,50).")
                if stop_g.strip() and stop_t is None:
                    hatalar.append("Stop okunamadı.")
                if hedef_g.strip() and hedef_t is None:
                    hatalar.append("Hedef okunamadı.")
                if tarih_g > bugun_tr:
                    hatalar.append("Tarih gelecekte olamaz.")
                yeni = None
                if not hatalar:
                    yeni = {"id": max([t["id"] for t in islemler], default=0) + 1, "tarih": tarih_g.isoformat(),
                            "kod": kod_t, "yon": yon_g, "lot": int(lot_g), "fiyat": round(fiyat_t, 2), "komisyon": kom_g / 100}
                    hatalar += A.portfoy_hesapla(islemler + [yeni])[2]
                if hatalar:
                    for h_ in hatalar:
                        st.error(h_)
                else:
                    islemler.append(yeni)
                    if stop_t or hedef_t:
                        hedefler.setdefault(kod_t, {})
                        if stop_t:
                            hedefler[kod_t]["stop"] = stop_t
                        if hedef_t:
                            hedefler[kod_t]["hedef"] = hedef_t
                    if A.portfoy_hesapla(islemler)[0].get(kod_t, {}).get("lot", 0) == 0:
                        hedefler.pop(kod_t, None)             # pozisyon kapandı: eski stop/hedef geçersiz
                    pf_kaydet()
                    st.success(f"Kaydedildi: {kod_t} {yon_g} {int(lot_g)} lot @ {fiyat_t:.2f}")
                    if abs(fiyat_t / A.fiyat_adimi(fiyat_t) - round(fiyat_t / A.fiyat_adimi(fiyat_t))) > 1e-4:
                        st.warning(f"{fiyat_t:.2f} TL, fiyat adımına ({A.fiyat_adimi(fiyat_t):g} TL) uymuyor: kayıt doğru mu?")

        poz, kapanan, hata_pf = A.portfoy_hesapla(islemler)
        for h_ in hata_pf:
            st.error(h_)
        acik = {k_: v_ for k_, v_ in poz.items() if v_["lot"] > 0}
        cik_kom = maliyet_yuzde / 100

        if not islemler:
            st.info("Henüz işlem yok. Yukarıdan ilk alışınızı ekleyin; ortalama maliyet, kâr/zarar ve uyarılar otomatik hesaplanır. "
                    "Veriler bu klasördeki portfoy.json dosyasında saklanır.")

        # ------------------------------------------------------- güncel fiyatlar
        elle = {}
        if acik:
            with st.expander("✍️ Güncel fiyatı elle gir (boşsa Yahoo günlük verisinin son fiyatı kullanılır)"):
                with st.form("pf_fiyat"):
                    kolonlar = st.columns(min(4, len(acik)))
                    for n_, k_ in enumerate(acik):
                        kolonlar[n_ % len(kolonlar)].text_input(k_, key=f"pf_elle_{k_}")
                    st.form_submit_button("Uygula")
                st.caption("Elle girilen fiyat, siz silene kadar bu oturumda geçerli kalır; eskimiş fiyatı temizlemeyi unutmayın.")
            for k_ in acik:
                v_ = A.sayi_oku(st.session_state.get(f"pf_elle_{k_}", ""))
                if v_:
                    elle[k_] = v_

        # ----------------------------------------------------------- pozisyonlar
        def tr_sayi(x, d=2, isaret=False):
            """Türkçe sayı biçimi: binlik ayıracı nokta, ondalık virgül (2.244,78)."""
            s_ = f"{x:+,.{d}f}" if isaret else f"{x:,.{d}f}"
            return s_.replace(",", "X").replace(".", ",").replace("X", ".")

        def alis_listesi(kod_a):
            """Açık pozisyonun alışları (son tam kapanıştan sonrakiler): [(lot, fiyat)], kısmi satış oldu mu."""
            lot_a, alislar_a, kismi_a = 0, [], False
            for t_ in sorted([x for x in islemler if x["kod"] == kod_a], key=lambda x: (str(x["tarih"]), int(x["id"]))):
                if t_["yon"] == "AL":
                    lot_a += int(t_["lot"])
                    alislar_a.append((int(t_["lot"]), float(t_["fiyat"])))
                else:
                    lot_a -= int(t_["lot"])
                    kismi_a = True
                    if lot_a <= 0:
                        lot_a, alislar_a, kismi_a = 0, [], False
            return alislar_a, kismi_a

        satirlar, kararlar = [], []
        top_maliyet = top_deger = 0.0
        try:
            xu_endeks = veri_cek("XU100", "2y", "1d")
        except Exception:
            xu_endeks = None
        for k_, v_ in acik.items():
            ort = v_["maliyet"] / v_["lot"]
            try:
                dk = veri_cek(k_, "2y", "1d")
            except Exception:
                dk = pd.DataFrame()
            yahoo_f = float(dk["Close"].iloc[-1]) if not dk.empty else None
            fiyat_k = elle.get(k_) or yahoo_f
            fiyat_var = fiyat_k is not None
            gun_pct = None                                           # bugünkü değişim: güncel fiyat / bir önceki kapanış
            if fiyat_var and not dk.empty and len(dk) > 1:
                gun_pct = (fiyat_k / float(dk["Close"].iloc[-2]) - 1) * 100
            fiyat_k = fiyat_k if fiyat_var else ort                  # fiyat yoksa K/Z sıfır sayılır, satır işaretlenir
            deger = v_["lot"] * fiyat_k
            kz_tl = deger * (1 - cik_kom) - v_["maliyet"]
            top_maliyet += v_["maliyet"]
            top_deger += deger
            hd = hedefler.get(k_, {})
            try:
                ar_k = arastirma_al(k_)
            except Exception:
                ar_k = None
            gz_k = {"dip_durum": ar_k["goz"]["durum"]["birlesim"]} if ar_k and ar_k.get("goz") else None
            q = (A.pozisyon_karari(dk, v_["lot"], ort, fiyat_k, kasa, tek_hisse_yuzde, max_kayip_eff,
                                   hd.get("stop"), hd.get("hedef"), cik_kom, gz_k, ufuk, xu_endeks) if (fiyat_var and not dk.empty) else None)
            if q:
                q["mevsim"] = mevsim_notu(ar_k)
                kararlar.append((k_, q))
            alis_a, kismi_a = alis_listesi(k_)
            satirlar.append({"Hisse": k_, "Lot": v_["lot"],
                             "Alış fiyatları": " · ".join(f"{l_} @ {tr_sayi(f_)}" for l_, f_ in alis_a) + (" *" if kismi_a else ""),
                             "Alış maliyeti (TL)": round(v_["maliyet"], 2),
                             "Ort. maliyet": round(ort, 2),
                             "Güncel": round(fiyat_k, 2) if fiyat_var else None,
                             "Bugün (%)": round(gun_pct, 2) if gun_pct is not None else None,
                             "Fiyat kaynağı": "elle" if k_ in elle else ("Yahoo" if yahoo_f else "YOK"),
                             "Değer (TL)": round(deger, 2), "K/Z (TL)": round(kz_tl, 2),
                             "K/Z (%)": round(kz_tl / v_["maliyet"] * 100, 1),
                             "Ağırlık (%)": round(deger / kasa * 100, 1),
                             "Günlük stop": q["stop"] if q else None, "Uyarı": q["etiket"] if q else "veri yok"})

        gerceklesen = sum(v_["gerceklesen"] for v_ in poz.values())
        gerceklesmemis = top_deger * (1 - cik_kom) - top_maliyet if acik else 0.0
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Yatırımdaki maliyet", f"{tr_s(top_maliyet, 0)} TL", f"kasanın %{top_maliyet / kasa * 100:.0f}'i", delta_color="off")
        m2.metric("Güncel değer", f"{tr_s(top_deger, 0)} TL")
        m3.metric("Gerçekleşmemiş K/Z", f"{tr_s(gerceklesmemis, 0)} TL",
                  f"{gerceklesmemis / top_maliyet * 100:+.1f}%" if top_maliyet else None)
        m4.metric("Gerçekleşen K/Z", f"{tr_s(gerceklesen, 0)} TL")
        m5.metric("Toplam K/Z", f"{tr_s(gerceklesen + gerceklesmemis, 0)} TL")
        st.caption(f"Gerçekleşmemiş K/Z, olası çıkış maliyeti (%{maliyet_yuzde:.2f}) düşülerek hesaplanır. Ağırlık, kenar çubuktaki "
                   f"'Toplam Kasanız' ({tr_s(kasa, 0)} TL) üzerinden alınır. Maliyet: ağırlıklı ortalama, alış komisyonu dahil.")
        if top_maliyet > kasa:
            st.warning("Portföy maliyeti kenar çubuktaki kasayı aşıyor: 'Toplam Kasanız' değerini güncelleyin, yoksa ağırlıklar yanlış çıkar.")

        if satirlar:
            df_pf = pd.DataFrame(satirlar)
            yesil, kirmizi = "color: #16a34a; font-weight: 600", "color: #dc2626; font-weight: 600"
            df_pf["Hisse"] = [("▲ " if b > 0 else "▼ " if b < 0 else "") + h if pd.notna(b) else h
                              for h, b in zip(df_pf["Hisse"], df_pf["Bugün (%)"])]
            stil = df_pf.style.format({"Alış maliyeti (TL)": tr_sayi, "Ort. maliyet": tr_sayi, "Güncel": tr_sayi,
                                       "Bugün (%)": lambda x: tr_sayi(x, 2, True), "K/Z (TL)": lambda x: tr_sayi(x, 2, True),
                                       "K/Z (%)": lambda x: tr_sayi(x, 1, True), "Değer (TL)": tr_sayi,
                                       "Ağırlık (%)": lambda x: tr_sayi(x, 1), "Günlük stop": tr_sayi}, na_rep="-")
            stil_map = getattr(stil, "map", None) or stil.applymap            # pandas 2.1+ 'map', eskisinde 'applymap'
            stil = stil_map(lambda v: "" if (pd.isna(v) or v == 0) else (yesil if v > 0 else kirmizi),
                            subset=["Bugün (%)", "K/Z (TL)", "K/Z (%)"])
            stil = getattr(stil, "map", None) or stil.applymap
            stil = stil(lambda v: yesil if str(v).startswith("▲") else (kirmizi if str(v).startswith("▼") else ""),
                        subset=["Hisse"])
            st.dataframe(stil, hide_index=True)
            st.caption("▲ yeşil: hisse bugün bir önceki kapanışa göre yükseldi, ▼ kırmızı: düştü. Kâr (+) yeşil, zarar (−) kırmızı. "
                       "Alış fiyatları: «lot @ fiyat»; alış maliyeti komisyon dahil toplam tutardır."
                       + (" * Kısmi satış yapılmış: ağırlıklı ortalama yönteminde hangi alışın satıldığı belli olmadığından liste o dönemin tüm alışlarını gösterir."
                          if any(str(r_).endswith("*") for r_ in df_pf["Alış fiyatları"]) else ""))
            if any(s_["Fiyat kaynağı"] == "YOK" for s_ in satirlar):
                st.warning("Bazı hisselerde fiyat alınamadı (K/Z sıfır sayıldı, uyarı üretilmedi). Fiyatı elle girin.")

            st.markdown("##### 🔔 Pozisyon uyarıları")
            sira_k = {"CIK": 0, "BEKLE": 1, "KAR_AL": 2, "AZALT": 3, "ILAVE": 4, "TUT": 5, "VERI_YOK": 6}
            gorun = {"CIK": st.error, "BEKLE": st.warning, "KAR_AL": st.warning, "AZALT": st.warning, "ILAVE": st.success}
            for k_, q in sorted(kararlar, key=lambda x: sira_k.get(x[1]["karar"], 9)):
                ek = f" Önerilen stop: **{q['onerilen_stop']:.2f}**." if q["onerilen_stop"] else ""
                stop_ek = "" if q["karar"] in ("CIK", "BEKLE") else f" Stop: {q['stop']:.2f} ({q['stop_kaynak']})."
                gorun.get(q["karar"], st.info)(
                    f"**{k_}** (%{q['kz_yuzde']:+.1f}, ağırlık %{q['agirlik']:.1f}): {q['etiket']}. {q['aciklama']}{ek}{stop_ek}"
                    f"{q.get('mevsim', '')}")
            st.caption("Uyarılar günlük kapanışa ve aynı kurallara (Bollinger + CCI + RSI, önceki 5 günün dibi) dayanır; gün içi sert "
                       "hareketlerde canlı fiyatı elle girin. Kural tabanlıdır, kâr garantisi veya yatırım tavsiyesi değildir. "
                       "Zarardaki pozisyona ekleme önerilmez.")

            with st.expander("🎯 Stop / hedef güncelle"):
                with st.form("pf_stophedef"):
                    s1, s2, s3 = st.columns(3)
                    sh_kod = s1.selectbox("Hisse", list(acik))
                    sh_stop = s2.text_input("Stop (boş = değiştirme)")
                    sh_hedef = s3.text_input("Hedef (boş = değiştirme)")
                    sh_temiz = st.checkbox("Bu hissenin stop ve hedefini temizle (varsayılan teknik stop'a dön)")
                    if st.form_submit_button("Güncelle"):
                        sv, hv = A.sayi_oku(sh_stop), A.sayi_oku(sh_hedef)
                        if (sh_stop.strip() and sv is None) or (sh_hedef.strip() and hv is None):
                            st.error("Stop veya hedef okunamadı.")
                        else:
                            if sh_temiz:
                                hedefler.pop(sh_kod, None)
                            else:
                                hedefler.setdefault(sh_kod, {})
                                if sv:
                                    hedefler[sh_kod]["stop"] = sv
                                if hv:
                                    hedefler[sh_kod]["hedef"] = hv
                            pf_kaydet()
                            st.success("Güncellendi. Sonraki yenilemede uyarılara yansır.")

        # ------------------------------------------------------ geçmiş ve silme
        # ------------------------------------------------ hisse bazında özet ve kartlar
        if st.session_state.get("pf_mesaj"):
            st.success(st.session_state.pop("pf_mesaj"))

        def islem_ekle(kod_t, yon_t, lot_t, fiyat_txt, tarih_t, kom_pct, saat_txt=""):
            fiyat_t = A.sayi_oku(fiyat_txt)
            saat_t = A.saat_oku(saat_txt)
            hat = []
            if saat_t is None:
                hat.append("Saat okunamadı (örn. 10:35); boş bırakabilirsiniz.")
            if fiyat_t is None:
                hat.append("Fiyat okunamadı (örn. 312,50).")
            if tarih_t > bugun_tr:
                hat.append("Tarih gelecekte olamaz.")
            if not hat:
                yeni_t = {"id": max([t["id"] for t in islemler], default=0) + 1, "tarih": tarih_t.isoformat(),
                          "kod": kod_t, "yon": yon_t, "lot": int(lot_t), "fiyat": round(fiyat_t, 2), "komisyon": kom_pct / 100}
                if saat_t:
                    yeni_t["saat"] = saat_t                      # isteğe bağlı, yalnızca bilgi (hesaba ve sıralamaya girmez)
                hat += A.portfoy_hesapla(islemler + [yeni_t])[2]
            if hat:
                for h_ in hat:
                    st.error(h_)
                return False
            islemler.append(yeni_t)
            pf_kaydet()
            st.session_state["pf_mesaj"] = f"Kaydedildi: {kod_t} {yon_t} {int(lot_t)} lot @ {fiyat_t:.2f}"
            return True

        tum_kodlar = sorted({t["kod"] for t in islemler})
        if tum_kodlar:
            satir_k = {s_["Hisse"]: s_ for s_ in satirlar}
            ozet = []
            for k_ in tum_kodlar:
                v_ = poz.get(k_, {"lot": 0, "gerceklesen": 0.0, "maliyet": 0.0})
                alis = sum(t["lot"] * t["fiyat"] * (1 + t.get("komisyon", 0)) for t in islemler if t["kod"] == k_ and t["yon"] == "AL")
                satis = sum(t["lot"] * t["fiyat"] * (1 - t.get("komisyon", 0)) for t in islemler if t["kod"] == k_ and t["yon"] == "SAT")
                sk = satir_k.get(k_)
                gm = sk["K/Z (TL)"] if (sk and v_["lot"] > 0) else 0
                trh = sorted(str(t["tarih"]) for t in islemler if t["kod"] == k_)
                ozet.append({"Hisse": k_, "Durum": "Açık" if v_["lot"] > 0 else "Kapalı", "Lot": v_["lot"],
                             "Dönem": f"{trh[0]} → {trh[-1] if v_['lot'] == 0 else 'devam ediyor'}",
                             "Toplam alış (TL)": round(alis), "Toplam satış (TL)": round(satis),
                             "Gerçekleşen K/Z (TL)": round(v_["gerceklesen"]), "Gerçekleşmemiş K/Z (TL)": round(gm),
                             "Toplam K/Z (TL)": round(v_["gerceklesen"] + gm),
                             "Toplam K/Z (%)": round((v_["gerceklesen"] + gm) / alis * 100, 2) if alis else None})
            st.markdown("##### 📊 Hisse bazında özet (kapanmış hisseler de listelenir)")
            st.dataframe(pd.DataFrame(ozet), hide_index=True)

            st.markdown("##### 📂 Hisselerim: ekleme, çıkış ve hisse geçmişi")
            sat_k = {}
            for r_ in kapanan:
                sat_k[r_["İşlem ID"]] = r_
            def hisse_karti(k_):
                v_ = poz.get(k_, {"lot": 0, "gerceklesen": 0.0, "maliyet": 0.0})
                acik_mi = v_["lot"] > 0
                with st.expander(f"{'📂' if acik_mi else '⚪'} {k_}"):
                    sk = satir_k.get(k_)
                    alis_k = sum(t["lot"] * t["fiyat"] * (1 + t.get("komisyon", 0)) for t in islemler if t["kod"] == k_ and t["yon"] == "AL")
                    gm_k = sk["K/Z (TL)"] if (sk and acik_mi) else 0
                    top_k = v_["gerceklesen"] + gm_k
                    t1, t2, t3 = st.columns(3)
                    t1.metric("Toplam K/Z (gerçekleşen + gerçekleşmemiş)", f"{tr_s(top_k, 2)} TL")
                    t2.metric("Toplam K/Z (%)", f"%{top_k / alis_k * 100:.2f}" if alis_k else "-")
                    t3.metric("Toplam alış tutarı", f"{tr_s(alis_k, 2)} TL")
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Eldeki lot", f"{v_['lot']}")
                    c2.metric("Ort. maliyet", f"{v_['maliyet'] / v_['lot']:.2f} TL" if acik_mi else "-")
                    c3.metric("Gerçekleşen K/Z", f"{tr_s(v_['gerceklesen'], 0)} TL")
                    c4.metric("Gerçekleşmemiş K/Z", f"{tr_s(sk['K/Z (TL)'], 0)} TL" if (sk and acik_mi) else "-")

                    fa, fs = st.columns(2)
                    with fa:
                        with st.form(f"pf_al_{k_}", clear_on_submit=True):
                            st.markdown("**➕ Ekle (AL)**")
                            a_lot = st.number_input("Lot", min_value=1, value=1, step=1, key=f"pf_al_lot_{k_}")
                            a_fiyat = st.text_input("Fiyat (TL)", key=f"pf_al_fiyat_{k_}")
                            a_tarih = st.date_input("Tarih", value=bugun_tr, key=f"pf_al_tarih_{k_}")
                            a_saat = st.text_input("Saat (isteğe bağlı, örn. 10:35)", key=f"pf_al_saat_{k_}")
                            a_kom = st.number_input("Komisyon + kayma %", 0.0, 2.0, float(maliyet_yuzde), 0.01, key=f"pf_al_kom_{k_}")
                            a_git = st.form_submit_button("Alışı kaydet", type="primary")
                        if a_git and islem_ekle(k_, "AL", a_lot, a_fiyat, a_tarih, a_kom, a_saat):
                            st.rerun()
                    with fs:
                        with st.form(f"pf_sat_{k_}", clear_on_submit=True):
                            st.markdown("**➖ Çıkış (SAT)**")
                            if not acik_mi:
                                st.caption("Elde lot yok: satış için önce alış ekleyin.")
                            s_lot = st.number_input("Lot", min_value=1, value=1, step=1, key=f"pf_sat_lot_{k_}")
                            s_hepsi = st.checkbox(f"Tüm lotu sat ({v_['lot']})", key=f"pf_sat_hepsi_{k_}")
                            s_fiyat = st.text_input("Fiyat (TL)", key=f"pf_sat_fiyat_{k_}")
                            s_tarih = st.date_input("Tarih", value=bugun_tr, key=f"pf_sat_tarih_{k_}")
                            s_saat = st.text_input("Saat (isteğe bağlı, örn. 10:35)", key=f"pf_sat_saat_{k_}")
                            s_kom = st.number_input("Komisyon + kayma %", 0.0, 2.0, float(maliyet_yuzde), 0.01, key=f"pf_sat_kom_{k_}")
                            s_git = st.form_submit_button("Satışı kaydet", type="primary", disabled=not acik_mi)
                        if s_git and islem_ekle(k_, "SAT", v_["lot"] if s_hepsi else s_lot, s_fiyat, s_tarih, s_kom, s_saat):
                            st.rerun()

                    trh_k = sorted(str(t["tarih"]) for t in islemler if t["kod"] == k_)
                    st.markdown(f"**Geçmiş işlemler: {trh_k[0]} → {trh_k[-1] if not acik_mi else 'devam ediyor'}**  "
                                f"{'🟢' if top_k >= 0 else '🔴'} {tr_s(top_k, 2, True)} TL")
                    satir_i = []
                    for t in sorted([x for x in islemler if x["kod"] == k_], key=lambda x: (str(x["tarih"]), x["id"]), reverse=True):
                        tutar = t["lot"] * t["fiyat"]
                        r_ = sat_k.get(t["id"])
                        satir_i.append({"ID": t["id"], "Tarih": t["tarih"], "Saat": t.get("saat", ""), "Yön": t["yon"], "Lot": t["lot"], "Fiyat": t["fiyat"],
                                        "Tutar (TL)": round(tutar, 2),
                                        "Satış K/Z (TL)": r_["K/Z (TL)"] if r_ else None,
                                        "Satış K/Z (%)": r_["K/Z (%)"] if r_ else None})
                    st.dataframe(pd.DataFrame(satir_i), hide_index=True)
                    st.caption("Satış K/Z: satış anındaki ağırlıklı ortalama maliyete göre, komisyon düşülmüş. "
                               "İşlemi düzeltmek için aşağıdaki 'İşlem geçmişi' bölümünü kullanın.")

                    onay = st.checkbox("Bu hisseyi ve tüm işlemlerini portföyden silmek istiyorum", key=f"pf_sil_onay_{k_}")
                    if st.button(f"🗑️ {k_} hissesini portföyden sil", key=f"pf_sil_{k_}", disabled=not onay):
                        islemler[:] = [t for t in islemler if t["kod"] != k_]
                        hedefler.pop(k_, None)
                        pf_kaydet()
                        st.session_state["pf_mesaj"] = f"{k_} portföyden silindi."
                        st.rerun()

            acik_kodlar = [k_ for k_ in tum_kodlar if poz.get(k_, {}).get("lot", 0) > 0]
            kapali_kodlar = [k_ for k_ in tum_kodlar if k_ not in acik_kodlar]
            if acik_kodlar:
                st.markdown("###### Açık pozisyonlar")
                for k_ in acik_kodlar:
                    hisse_karti(k_)
            if kapali_kodlar:
                st.markdown("###### Kapanan pozisyonlar (silene kadar toplam K/Z görünür kalır)")
                for k_ in kapali_kodlar:
                    hisse_karti(k_)
        if islemler:
            with st.expander("🧾 İşlem geçmişi, silme ve dışa aktarma"):
                gecmis = pd.DataFrame(islemler).sort_values(["tarih", "id"], ascending=False)
                gecmis["komisyon (%)"] = (gecmis["komisyon"] * 100).round(3)
                st.dataframe(gecmis.drop(columns=["komisyon"]), hide_index=True)
                st.markdown("**✏️ İşlemi düzelt**")
                duz_id = st.selectbox(
                    "Düzeltilecek işlem", [t["id"] for t in sorted(islemler, key=lambda x: (str(x["tarih"]), x["id"]), reverse=True)],
                    index=None, placeholder="İşlem seçin",
                    format_func=lambda i_: next(f"#{t['id']} · {t['tarih']} · {t['kod']} {t['yon']} {t['lot']} lot @ {t['fiyat']:.2f}"
                                                for t in islemler if t["id"] == i_))
                if duz_id is not None:
                    tm = next(t for t in islemler if t["id"] == duz_id)
                    with st.form(f"pf_duzelt_{duz_id}"):
                        d1, d2, d3, d4 = st.columns(4)
                        d_kod = d1.text_input("Hisse kodu", value=tm["kod"])
                        d_yon = d2.radio("Yön", ["AL", "SAT"], index=0 if tm["yon"] == "AL" else 1, horizontal=True)
                        d_lot = d3.number_input("Lot", min_value=1, value=int(tm["lot"]), step=1)
                        d_fiyat = d4.text_input("Fiyat (TL)", value=f"{float(tm['fiyat']):.2f}".replace(".", ","))
                        e1, e2, e3 = st.columns(3)
                        try:
                            d_tarih0 = datetime.strptime(str(tm["tarih"])[:10], "%Y-%m-%d").date()
                        except Exception:
                            d_tarih0 = bugun_tr
                        d_tarih = e1.date_input("Tarih", value=d_tarih0)
                        d_kom = e2.number_input("Komisyon + kayma % (tek yön)", 0.0, 2.0,
                                                round(float(tm.get("komisyon", 0.0)) * 100, 3), 0.01)
                        d_saat = e3.text_input("Saat (isteğe bağlı)", value=str(tm.get("saat", "")))
                        d_git = st.form_submit_button("Değişikliği kaydet", type="primary")
                    if d_git:
                        d_kod_t = d_kod.strip().upper().replace(".IS", "")
                        d_fiyat_t = A.sayi_oku(d_fiyat)
                        d_hata = []
                        d_saat_t = A.saat_oku(d_saat)
                        if d_saat_t is None:
                            d_hata.append("Saat okunamadı (örn. 10:35); boş bırakabilirsiniz.")
                        if not d_kod_t:
                            d_hata.append("Hisse kodu boş.")
                        if d_fiyat_t is None:
                            d_hata.append("Fiyat okunamadı (örn. 312,50).")
                        if d_tarih > bugun_tr:
                            d_hata.append("Tarih gelecekte olamaz.")
                        if not d_hata:
                            yeni_t = {**tm, "tarih": d_tarih.isoformat(), "kod": d_kod_t, "yon": d_yon, "lot": int(d_lot),
                                      "fiyat": round(d_fiyat_t, 2), "komisyon": d_kom / 100}
                            if d_saat_t:
                                yeni_t["saat"] = d_saat_t
                            else:
                                yeni_t.pop("saat", None)
                            aday = [yeni_t if t["id"] == duz_id else t for t in islemler]
                            d_hata += A.portfoy_hesapla(aday)[2]
                        if d_hata:
                            for h_ in d_hata:
                                st.error(h_)
                        else:
                            islemler[:] = aday
                            p_son = A.portfoy_hesapla(islemler)[0]
                            for k_ in [x for x in hedefler if p_son.get(x, {}).get("lot", 0) == 0]:
                                hedefler.pop(k_)
                            pf_kaydet()
                            st.rerun()
                sil = st.multiselect("Silinecek işlem ID'leri", [t["id"] for t in islemler])
                if st.button("🗑️ Seçili işlemleri sil") and sil:
                    kalan = [t for t in islemler if t["id"] not in sil]
                    h2_ = A.portfoy_hesapla(kalan)[2]
                    if h2_:
                        st.error("Bu işlemler silinirse kalan kayıtlar tutarsız olur (eldekinden fazla satış): " + " | ".join(h2_))
                    else:
                        islemler[:] = kalan
                        for k_ in [x for x in hedefler if A.portfoy_hesapla(islemler)[0].get(x, {}).get("lot", 0) == 0]:
                            hedefler.pop(k_)
                        pf_kaydet()
                        st.rerun()
                st.download_button("⬇️ İşlemleri CSV indir", gecmis.to_csv(index=False).encode("utf-8-sig"),
                                   "portfoy_islemler.csv", "text/csv")

# ============================================================ GEÇMİŞ TEST
with tab_test:
    st.subheader(f"{secili_hisse}: aynı kural son ~60 işlem gününde nasıl çalışırdı?")
    be_kisa = "+1R'de stop girişe, " if be_r else ""
    st.caption(f"Kural: 10:15'ten sonra 5 dk kapanışı OR tavanı üstündeyse (hacim ≥ {min_rvol:g}×, üst fitil ≤ {MAKS_FITIL:g}, "
               f"kovalama ≤ 0.5R) sonraki mum açılışından al, stop = {stop_etiket}, hedef = {hedef_r:g}R, en geç {son_giris}, "
               f"{be_kisa}gün sonunda kapat, tek yön maliyet %{maliyet_yuzde:.2f}. "
               f"Aynı mumda stop ve hedef görülürse stop sayılır.")
    if not ob:
        st.info("Bu ayarlarla işlem üretilemedi.")
    else:
        a, b, c, d, e = st.columns(5)
        a.metric("İşlem / Gün", f"{ob['islem']} / {ob['gun']}")
        b.metric("Kazanma", f"%{ob['kazanma']:.0f}")
        c.metric("Ort. R", f"{ob['ort_r']:+.2f}", f"± {ob['hata']:.2f} (std. hata)", delta_color="off")
        d.metric("Toplam R", f"{ob['toplam_r']:+.1f}")
        e.metric("Profit Factor", "∞" if np.isinf(ob["pf"]) else f"{ob['pf']:.2f}")
        if ob["anlamli"]:
            st.success("Ortalama R, 2 standart hata payıyla bile pozitif: istatistiksel olarak umut verici.")
        elif ob["ort_r"] > 0:
            st.warning("Ortalama pozitif ama örneklem küçük/gürültülü: şans olabilir. Kanıtlanmış sayılmaz.")
        else:
            st.error("Ortalama R sıfır veya negatif: bu ayarlarla bu hissede kural geçmişte para kaybettirirdi.")
        st.line_chart(trades.set_index("Tarih")["R"].cumsum().rename("Kümülatif R"))
        st.dataframe(trades, hide_index=True)

    st.markdown("---")
    st.markdown(f"**Günlük dip-dönüşü kuralı** (CCI −{A.cci_esik()} üstüne dönüş + yükselen kapanış; ertesi gün açılıştan al; "
                "stop = son 5 günün dibi; hedef = Bollinger orta bandı; en çok 15 gün; son ~2 yıl)")
    gtr = A.gunluk_backtest(dd, maliyet=maliyet)
    goz = A.ozet(gtr, len(dd))
    if goz:
        g1, g2, g3, g4 = st.columns(4)
        g1.metric("İşlem", f"{goz['islem']}")
        g2.metric("Kazanma", f"%{goz['kazanma']:.0f}")
        g3.metric("Ort. R", f"{goz['ort_r']:+.2f}", f"± {goz['hata']:.2f}", delta_color="off")
        g4.metric("Toplam R", f"{goz['toplam_r']:+.1f}")
        if goz["anlamli"]:
            st.success("Bu hissede kural istatistiksel olarak umut verici.")
        else:
            st.warning("İşlem sayısı az; sonuç tek hissede kanıt sayılmaz. Tarayıcı sekmesindeki havuzlu sonuca bakın.")
        st.dataframe(gtr, hide_index=True)
    else:
        st.info("Bu hissede son ~2 yılda kural işlem üretmedi.")

    st.markdown("---")
    st.markdown("**Giriş yöntemi karşılaştırması** (aynı stop, hedef ve filtrelerle)")
    kar_satir = []
    for ad, gm in (("Kırılım kapanışında gir", "kirilim"), ("Retest bekle (OR tavanına dönüp tutunursa)", "retest")):
        t_, g_ = A.orb_backtest(df5, stop_kod, hedef_r, son_giris, maliyet, giris_modu=gm, **BT_KW)
        o_ = A.ozet(t_, g_)
        kar_satir.append({"Giriş yöntemi": ad, "İşlem": o_["islem"] if o_ else 0,
                          "Kazanma %": round(o_["kazanma"]) if o_ else None,
                          "Ort. R": round(o_["ort_r"], 2) if o_ else None,
                          "± Hata": round(o_["hata"], 2) if o_ and o_["hata"] == o_["hata"] else None,
                          "Toplam R": round(o_["toplam_r"], 1) if o_ else None})
    st.dataframe(pd.DataFrame(kar_satir), hide_index=True)
    st.caption("Retest, sahte kırılımları eler ama bazı güçlü hareketleri kaçırır. Fark, hata payının içindeyse "
               "birini diğerine tercih etmek için kanıt yoktur.")

    st.markdown("---")
    st.markdown("**Parametre taraması: eğitim / sınama ayrımlı** (stop yeri × hedef × saat × hacim filtresi × giriş yöntemi × başabaş)")
    st.caption("Günlerin ilk %70'i eğitim, son %30'u sınama. Tablo yalnızca eğitim sonucuna göre sıralanır; "
               "sınama sütunları 'seçtiğim ayar görmediği günlerde de çalıştı mı?' sorusunun cevabıdır.")
    if st.button("🔬 Taramayı Çalıştır"):
        with st.spinner("Yaklaşık 120 kombinasyon deneniyor..."):
            tablo, oz_g = A.parametre_tara(df5, maliyet)
        if tablo.empty:
            st.info("Sonuç üretilemedi (yeterli işlem veya gün yok).")
        else:
            st.dataframe(tablo.head(15), hide_index=True)
            if oz_g and oz_g["ilk10_sinama_ort"] == oz_g["ilk10_sinama_ort"]:
                st.markdown(f"**Eğitimde en iyi 10 ayarın sınama ortalaması: {oz_g['ilk10_sinama_ort']:+.2f} R** "
                            f"(%{oz_g['ilk10_sinama_pozitif']:.0f}'i pozitif) · tüm {oz_g['kombinasyon']} ayarın sınama ortalaması: "
                            f"{oz_g['tum_sinama_ort']:+.2f} R · sınama başlangıcı: {oz_g['kesim']}")
                if oz_g["ilk10_sinama_ort"] <= 0:
                    st.error("Eğitimde iyi görünen ayarlar sınamada tutmadı: geçmişe uydurma. Bu ayarlara güvenmeyin.")
                elif oz_g["ilk10_sinama_ort"] <= oz_g["tum_sinama_ort"]:
                    st.warning("En iyi seçilen ayarlar, rastgele seçilenlerden iyi değil: seçimin değeri yok.")
                else:
                    st.info("Sınama pozitif, ama sınama döneminde işlem sayısı azdır (tabloda 'Sınama ± hata'ya bakın). "
                            "Hata payının 2 katını aşmayan sonuçlar şans olabilir; en güvenilir kanıt, parayı koymadan önce "
                            "birkaç hafta gerçek zamanlı (kâğıt üzerinde) izlemektir.")
            st.caption("⚠️ Ayarlar birbirine çok benzer olduğundan 120 kombinasyon 120 bağımsız kanıt değildir. "
                       "60 günde hisse başına 20-30 işlem azdır.")

# ===================================================================== GRAFİK
with tab_grafik:
    zs = st.radio("Zaman dilimi:", ["Günlük", "4 Saatlik", "1 Saatlik", "15 Dakikalık", "5 Dakikalık"],
                  horizontal=True, key="tam_periyot")
    pm = {"Günlük": ("1y", "1d"), "4 Saatlik": ("6mo", "4h"), "1 Saatlik": ("3mo", "1h"),
          "15 Dakikalık": ("10d", "15m"), "5 Dakikalık": ("5d", "5m")}
    p, i = pm[zs]
    if i == "1d":                                   # v1.22: günlük grafikte veri süresi seçilebilir (1/2/3 yıl)
        p = {"6 ay": "6mo", "1 yıl": "1y", "2 yıl": "2y", "3 yıl": "3y"}[st.radio("Günlük veri süresi:", ["6 ay", "1 yıl", "2 yıl", "3 yıl"], index=0,
                                                                   horizontal=True, key="tam_gun_sure")]
    df_tam = veri_cek(secili_hisse, p, i)
    if not df_tam.empty:
        tv_grafik_ciz(df_tam, f"tv_tam_{secili_hisse}_{i}_{p}", vwap_goster=i in ("5m", "15m", "1h"), kod=secili_hisse,
                      n=800 if i == "1d" else (300 if i == "15m" else 150))

# ==================================================================== TARAYICI
with tab_tarama:
    st.subheader("🔍 Tarayıcı: günlük bağlam (Bollinger + CCI + RSI) ve gün içi ORB zamanlaması")
    st.caption("Kural: bant dibi veya tepesi TEK BAŞINA sinyal değildir (fiyat bandı yürüyebilir). "
               f"AL = CCI −{A.cci_esik()} üstüne dönüş + yükselen kapanış (veya trend içi geri çekilme). "
               f"SAT = CCI +{A.cci_esik()} altına dönüş + düşen kapanış, ya da {A.ema_adi(True)} altına kapanış; dipte asla SAT verilmez. "
               "Dipteyken: yeni alma, elindeyse satma, dönüşü bekle. Gün içi ORB sadece zamanlama bilgisidir.")
    if nabiz and (nabiz["carpan"] < 1 or nabiz["zayif"]):
        st.warning(f"📉 Piyasa nabzı zayıf ({nabiz['rejim']}, BIST 100 5 günde {nabiz['bes_gun']:+.1f}%). "
                   f"AL sinyallerinde lotu küçültün (önerilen risk çarpanı ×{nabiz['carpan']:g}); "
                   f"endeks baskısında sağlam hisseler de sürüklenebilir.")
    t1, t2 = st.columns([3, 1])
    taranacaklar = t1.multiselect("Taranacak Hisseler:", st.session_state.hisse_listesi,
                                  default=st.session_state.hisse_listesi)
    sadece = t2.checkbox("Sadece sinyal olanlar", value=False)

    if st.button("🚀 Seçili Hisseleri Şimdi Tara", type="primary"):
        if not taranacaklar:
            st.warning("En az bir hisse seçin.")
        else:
            satirlar, havuz, bar, yazi = [], [], st.progress(0), st.empty()
            for idx, kod in enumerate(taranacaklar):
                yazi.text(f"Taranıyor ({idx + 1}/{len(taranacaklar)}): {kod}")
                bar.progress((idx + 1) / len(taranacaklar))
                dd_t = veri_cek(kod, "2y", "1d")
                g_t = A.gunluk_sinyal(dd_t) if not dd_t.empty else None
                if g_t is None:
                    continue
                if sadece and g_t["tetik"] in ("YOK", "TREND"):
                    continue
                tr_t = A.gunluk_backtest(dd_t, maliyet=maliyet)
                if not tr_t.empty:
                    havuz.append(tr_t)
                orb = "—"
                d5 = veri_cek(kod, "60d", "5m")
                d5 = A.seans_filtrele(d5) if not d5.empty else d5
                ob_t = A.bugun_or(d5) if not d5.empty else None
                if ob_t:
                    son5 = float(d5["Close"].iloc[-1])
                    vw_t = A.vwap(d5).iloc[-1]
                    if son5 > ob_t["tavan"]:
                        orb = "🟢 OR tavanı üstü" + (" + VWAP üstü" if pd.notna(vw_t) and son5 > vw_t else "")
                    elif son5 < ob_t["taban"]:
                        orb = "🔻 OR tabanı altı (gün içi zayıf)"
                    else:
                        orb = "⚪ aralık içinde"
                satirlar.append({
                    "Hisse": kod, "Günlük Karar": g_t["etiket"], "Aksiyon": g_t["aksiyon"],
                    "%B": g_t["pctb"], "CCI": g_t["cci"], "RSI": g_t["rsi"], "Gün İçi (ORB)": orb,
                    "Veri Tarihi": dd_t.index[-1].strftime("%d.%m"), "tetik": g_t["tetik"]})
            yazi.empty()
            bar.empty()
            if not satirlar:
                st.info("Filtreye uygun hisse bulunamadı.")
            else:
                sira = {"AL": 0, "SAT": 1, "IZLE": 2, "ASIRI_ALIM": 3, "TREND": 4, "YOK": 5}
                df_s = pd.DataFrame(satirlar)
                df_s = df_s.sort_values("tetik", key=lambda x: x.map(sira)).reset_index(drop=True)
                gorunen = ["Hisse", "Günlük Karar", "Aksiyon", "%B", "CCI", "RSI", "Gün İçi (ORB)", "Veri Tarihi"]
                bolumler = [("🟢 AL sinyali verenler", ["AL"]),
                            ("🔴 SAT / ÇIK sinyali verenler (elinde varsa)", ["SAT"]),
                            ("🟡 İZLE: dip, üst bant veya trend (henüz tetik yok)", ["IZLE", "ASIRI_ALIM", "TREND"])]
                for baslik, kodlar in bolumler:
                    alt_df = df_s[df_s["tetik"].isin(kodlar)]
                    st.markdown(f"### {baslik}")
                    if alt_df.empty:
                        st.write("Yok")
                    else:
                        st.dataframe(alt_df[gorunen], hide_index=True)
                with st.expander("Nötr olanlar"):
                    st.dataframe(df_s[df_s["tetik"] == "YOK"][gorunen], hide_index=True)

                st.markdown("---")
                st.markdown("**Dip-dönüşü kuralının geçmişi (listedeki tüm hisseler, havuzlu, son ~2 yıl)**")
                if havuz:
                    toplam = pd.concat(havuz, ignore_index=True)
                    oz = A.ozet(toplam, len(taranacaklar))
                    h1, h2, h3, h4 = st.columns(4)
                    h1.metric("İşlem", f"{oz['islem']}")
                    h2.metric("Kazanma", f"%{oz['kazanma']:.0f}")
                    h3.metric("Ort. R", f"{oz['ort_r']:+.2f}", f"± {oz['hata']:.2f}", delta_color="off")
                    h4.metric("Toplam R", f"{oz['toplam_r']:+.1f}")
                    if oz["anlamli"]:
                        st.success("Havuzlu sonuç, 2 standart hata payıyla bile pozitif. Yine de geçmiş, gelecek değildir.")
                    elif oz["ort_r"] > 0:
                        st.warning("Ortalama pozitif ama kanıtlanmış sayılmaz (hata payı büyük).")
                    else:
                        st.error("Ortalama R sıfır veya negatif: bu kural listedeki hisselerde geçmişte para kaybettirirdi. "
                                 "AL sinyallerine güvenmeyin.")
                else:
                    st.info("Kural geçmişte işlem üretmedi.")
                st.caption("Gün içi ORB sütunu sadece zamanlamadır. 'AL' varken ORB tavan üstüyse giriş zamanı uygun; "
                           "ORB taban altıysa günlük AL'a rağmen gün içi zayıflık var, tetiği bekleyin.")

# =================================================================== ARAŞTIRMA
with tab_arastirma:
    st.subheader(f"🔬 {secili_hisse}: gösterge uyumu ve mevsimsellik (alınabilen tüm geçmiş, günlük)")
    st.caption("Soru 1: Bu hissede Bollinger alt bant, RSI ve CCI dönüşleri geçmişte gerçekten işe yaramış mı? "
               "Soru 2: Bu hisse belirli aylarda sistematik olarak yükseliyor mu? "
               "'Fazla' = kuralın getirisi − hissenin her gün alınsaymış ortalaması; yani hissenin kendi yükselişi sayılmaz. "
               "Geçmiş, gelecek değildir.")
    try:
        ar = arastirma_al(secili_hisse)
    except Exception as e_:
        ar, hata_ar = None, str(e_)
    else:
        hata_ar = ""
    if not ar or ar["g"] is None:
        st.info("Günlük geçmiş veri alınamadı ya da 3 yıldan kısa" + (f" ({hata_ar})" if hata_ar else "") + ". "
                "Yeni halka arz edilmiş hisselerde sınama yapılamaz.")
    else:
        goz = ar["goz"]
        st.caption(f"📡 Veri kaynağı: {ar['kaynak']}.")
        if ar.get("isy_hata"):
            st.warning(f"İş Yatırım'dan alınamadı, Yahoo kullanıldı. Sebep: {ar['isy_hata']}")
        if str(ar["kaynak"]).startswith("İş Yatırım"):
            st.caption("İş Yatırım sayfası açılış fiyatı vermez: açılış, önceki kapanış kabul edildi (sinyal günü kapanışından alındığı varsayılır). "
                       "Fiyatın bölünme/bedelsiz için düzeltilmiş olup olmadığı doğrulanmadı; sıçrama uyarısına dikkat edin.")
        st.markdown(f"##### 1) Gösterge kuralları: {goz['yil']:g} yıl, veri tarihi {ar['son']}")
        st.caption("Olay: kapanışta kural tetiklenir → ertesi gün açılıştan al → 5/10/20 gün sonra kapanışta sat (tek yön maliyet düşülür; "
                   "tekrarlayan sinyaller arası en az 5 gün). Eğitim/sınama: günlerin ilk %70'i / son %30'u "
                   f"(sınama başlangıcı {goz['kesim_tarih']}). '✅ uyuyor' için: ≥12 işlem, t ≥ 2 ve sınama döneminde de pozitif fazla.")
        st.dataframe(ar["g"].drop(columns=["_anahtar"]), hide_index=True)
        if goz["en_iyi"]:
            st.success(f"Bu hissede en tutarlı tek gösterge: **{goz['en_iyi_ad']}** (hem tüm dönemde hem sınama döneminde hissenin "
                       f"kendi ortalamasının üstünde).")
        else:
            st.warning("Bu hissede tek bir gösterge, kanıt eşiğini (t ≥ 2 ve sınamada pozitif) geçemedi. Dönüş sinyallerini tek başına "
                       "güven kaynağı yapmayın.")
        dd_ = goz["durum"]["birlesim"]
        st.info({"uyuyor": "Üçlü dip dönüşü (iğne + RSI + CCI) bu hissede geçmişte işe yaramış: Portföy sekmesi, teknik stop kırıldığında "
                           "dönüş teyidi için bekler.",
                 "belirsiz": "Üçlü dip dönüşü bu hissede kanıtlanamadı (az işlem veya zayıf fark): Portföy sekmesi yine de en çok "
                             "1 ek kapanış bekler, ama bu bekleme sınama desteği olmadan yapılır.",
                 "uymuyor": "Üçlü dip dönüşü bu hissede geçmişte hissenin kendi ortalamasından iyi çıkmadı: Portföy sekmesi stop "
                            "kırılınca beklemez, ÇIK der."}[dd_])
        if goz["sicrama"]:
            st.warning(f"Veride {goz['sicrama']} adet %20 üstü günlük sıçrama var (bölünme/bedelsiz düzeltme hatası olabilir). "
                       "Çevresindeki ±60 gün sınamadan çıkarıldı.")

        st.markdown("##### 2) Mevsimsellik: hangi aylarda yükseliyor?")
        m = ar["m"]
        if m is None or m.empty:
            st.info("Mevsimsellik hesaplanamadı.")
        else:
            temel = "Endekse göre fazla %" if ar["endeks_var"] else "Ort. getiri %"
            st.caption("Karar, BIST 100'e göre fazla getiriye bakar (enflasyon ve genel yükselişi ayıklamak için). "
                       "'güçlü': ≥8 yıl, yılların ≥%70'inde aynı yön, |t| ≥ 2, ilk ve son yarıda aynı işaret. "
                       "Her ay için yalnızca ~10 gözlem var; 12 ay baktığınız için şans eseri güzel görünen kalıp çıkması normaldir. "
                       "Nedeni mantıklı (örn. kış doğalgaz/yakıt talebi) ve çoğu yılda tekrarlıyorsa daha çok güven verir.")
            st.dataframe(m.drop(columns=["ay_no"]), hide_index=True)
            grafik = m.assign(Ay=m["ay_no"].map(lambda x: f"{x:02d} {A.AY_ADLARI[x - 1]}")).set_index("Ay")[temel]
            st.bar_chart(grafik.rename(temel))
            ay_sec = st.selectbox("Yıllara göre dağılımı gör:", list(range(1, 13)),
                                  index=datetime.now(timezone(timedelta(hours=3))).month - 1,
                                  format_func=lambda x: A.AY_ADLARI[x - 1])
            if ay_sec in ar["aylik"].columns:
                st.bar_chart(ar["aylik"][ay_sec].dropna().rename(f"{A.AY_ADLARI[ay_sec - 1]} getirisi (%)"))
            if ar["kismi"] is not None:
                st.caption(f"İçinde bulunduğumuz ay şimdilik %{ar['kismi'] * 100:+.1f} (istatistiğe dahil değil).")

    with st.expander("🔌 İş Yatırım veri kaynağını dene (bağlantı testi)"):
        st.caption("Seçili hisse için İş Yatırım'dan veri çekmeyi doğrudan dener; önbelleğe bakmaz. Hata çıkarsa mesajı paylaşın.")
        if st.button("Şimdi dene", key="isy_test"):
            d_, b_ = A.isy_gunluk(secili_hisse)
            if d_ is None:
                st.error(b_)
            else:
                st.success(b_)
                st.dataframe(pd.concat([d_.head(3), d_.tail(3)]).round(2))

    st.markdown("---")
    st.markdown("##### 📋 Listedeki tüm hisseler")
    st.caption("İlk taramada her hisse için alınabilen tüm geçmiş indirilir (25 hisse için birkaç dakika sürebilir); sonra 6 saat önbellekte kalır.")
    if st.button("🔬 Listeyi tara (tüm geçmiş)"):
        satir, bar, yazi, toplam_hucre, guclu_hucre = [], st.progress(0), st.empty(), 0, 0
        bu_ay = datetime.now(timezone(timedelta(hours=3))).month
        for idx, kod in enumerate(st.session_state.hisse_listesi):
            yazi.text(f"Araştırılıyor ({idx + 1}/{len(st.session_state.hisse_listesi)}): {kod}")
            bar.progress((idx + 1) / len(st.session_state.hisse_listesi))
            try:
                r_ = arastirma_al(kod)
            except Exception:
                r_ = None
            if not r_ or r_["g"] is None:
                satir.append({"Hisse": kod, "Üçlü dip dönüşü": "veri yok", "En tutarlı gösterge": "—", "Uyan kural sayısı": None,
                              f"{A.AY_ADLARI[bu_ay - 1]} mevsimi": "—", "Güçlü yükseliş ayları": "—"})
                continue
            gz_ = r_["goz"]
            mm = r_["m"]
            ay_s = "—"
            guclu_aylar = []
            if mm is not None and not mm.empty:
                toplam_hucre += len(mm)
                guclu_hucre += int(mm["Sonuç"].str.startswith("✅").sum())
                guclu_aylar = mm[mm["Sonuç"].str.startswith("✅")]["Ay"].tolist()
                bs = mm[mm["ay_no"] == bu_ay]
                if not bs.empty:
                    b0 = bs.iloc[0]
                    ay_s = f"{b0['Sonuç']} (%{b0['Yükselen yıl %']:.0f} yıl yükseldi)"
            satir.append({"Hisse": kod,
                          "Üçlü dip dönüşü": {"uyuyor": "✅ uyuyor", "uymuyor": "❌ uymuyor", "belirsiz": "❔ belirsiz"}[gz_["durum"]["birlesim"]],
                          "En tutarlı gösterge": gz_["en_iyi_ad"] or "—",
                          "Uyan kural sayısı": sum(1 for d_ in gz_["durum"].values() if d_ == "uyuyor"),
                          f"{A.AY_ADLARI[bu_ay - 1]} mevsimi": ay_s,
                          "Güçlü yükseliş ayları": ", ".join(guclu_aylar) or "—"})
        yazi.empty()
        bar.empty()
        st.session_state["arastirma_liste"] = (pd.DataFrame(satir), toplam_hucre, guclu_hucre)
    if "arastirma_liste" in st.session_state:
        tablo_l, th, gh = st.session_state["arastirma_liste"]
        st.dataframe(tablo_l, hide_index=True)
        if th:
            beklenen = 0.03 * th
            st.caption(f"Çoklu test uyarısı: {th} hisse-ay hücresi sınandı, {gh} tanesi 'güçlü' çıktı. Yalnızca şansla bile kabaca "
                       f"{beklenen:.0f} civarı 'güçlü' çıkması beklenir (tek başına t ≥ 2 için ~%4-5 olasılık). "
                       "Çıkan sayı bunun belirgin üstünde değilse mevsimsellik kanıtı zayıftır; nedeni mantıklı olanlar öne çıkar.")
    st.caption("TradingView'ın al/sat özeti geçmiş vermediği için sınanamaz; bu sekmeye eklenmedi. "
               "Yahoo'nun bölünme/bedelsiz düzeltmeleri BIST'te bazen hatalı olur; sıçramalar uyarı olarak gösterilir.")

# ===================================================================== v3 TARAMA
with tab_v3:
    st.subheader("🎯 Strateji v3 — Günlük BIST 100 Tarama (Alert-First)")
    st.caption("Kural: XU100 EMA50 üstünde (2 günlük histerez) AND close > EMA50 AND EMA12 > EMA50 AND 40 ≤ RSI ≤ 75 AND RVOL ≥ 1.2. "
               "Stop = Giriş − 1,5 × ATR14. Çıkış: +2R'de %50 satıp stop maliyete çekilir, kalan %50 EMA25 izlenir (20 gün zaman durumu). "
               "Tarama yalnızca AL adayı bulur; portfoy.json'a yazılmaz. Giriş kararı sizde, Fiba terminalinde manuel yapılır.")
    
    import uyari as UYARI
    
    col1, col2 = st.columns([3, 1])
    taranacak_v3 = col1.multiselect("Taranacak Hisseler:", A.EVREN, default=A.EVREN, key="v3_taranacaklar")
    sadece_sinyal_v3 = col2.checkbox("Sadece sinyal olanlar", value=True, key="v3_sadece_sinyal")
    
    if st.button("🚀 v3 Tarama Başlat (BIST 100)", type="primary", key="v3_tara_btn"):
        if not taranacak_v3:
            st.warning("En az bir hisse seçin.")
        else:
            xu100_df, _ = UYARI.gunluk_veri("XU100", taze=True)
            xu_ok_series = None
            if xu100_df is not None and not xu100_df.empty:
                xu_ok_series = A.xu100_regime_ok(xu100_df)
            
            from analiz import _align_xu100
            
            sinyaller_v3 = []
            veri_yok_v3 = []
            bar_v3 = st.progress(0)
            yazi_v3 = st.empty()
            
            for idx, kod in enumerate(taranacak_v3, 1):
                yazi_v3.text(f"Taranıyor ({idx}/{len(taranacak_v3)}): {kod}")
                bar_v3.progress(idx / len(taranacak_v3))
                
                df_v, sebep_v = UYARI.gunluk_veri(kod, taze=True)
                if df_v is None:
                    veri_yok_v3.append((kod, sebep_v))
                    continue
                
                xu_ok_bool = False
                if xu_ok_series is not None:
                    xu_ok_arr = _align_xu100(xu_ok_series, df_v.index)
                    xu_ok_bool = bool(xu_ok_arr[-1]) if len(xu_ok_arr) > 0 else False
                
                sinyal = A.gunluk_sinyal_v3(df_v, xu_ok_bool)
                if sinyal is None:
                    continue
                
                entry = sinyal["entry"]
                risk = sinyal["risk"]
                atr_val = sinyal["atr"]
                stop = sinyal["stop"]
                
                max_risk_tl = kasa * float(ayar["risk_yuzde"]) / 100 * risk_carpani
                maliyet_l = float(ayar["maliyet_yuzde"]) / 100
                lot = int(max(0, min(max_risk_tl // (risk * (1 + maliyet_l)), kasa // entry)))
                if lot <= 0:
                    lot = 1
                
                risk_tl = lot * risk
                tutar = lot * entry
                
                sinyaller_v3.append({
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
            
            bar_v3.empty()
            yazi_v3.empty()
            
            if sinyaller_v3:
                st.success(f"✅ {len(sinyaller_v3)} v3 AL adayı bulundu ({len(taranacak_v3)} hisse tarandı).")
                st.markdown("### 🟢 v3 AL Adayları")
                satir_v3 = []
                for s_ in sinyaller_v3:
                    satir_v3.append({
                        "Hisse": s_["kod"],
                        "Giriş (TL)": f"{s_['entry']:.2f}",
                        "Stop (TL)": f"{s_['stop']:.2f}",
                        "Lot": s_["lot"],
                        "Risk (TL)": f"{s_['risk_tl']:.0f}",
                        "Tutar (TL)": f"{s_['tutar']:.0f}",
                        "RSI": f"{s_['rsi']:.0f}",
                        "RVOL": f"{s_['rvol']:.2f}",
                        "ATR": f"{s_['atr']:.2f}",
                    })
                st.dataframe(pd.DataFrame(satir_v3), hide_index=True)
                st.caption("⚠️ Bu bir otomatik giriş değildir. Portföye eklemek için FibaBanka terminalinde manuel alış yapın, "
                           "sonra aşağıdaki 'v3 Pozisyon Kaydı' bölümünden portfoy.json'a ekleyin.")
            else:
                st.info("🟡 v3 AL sinyali bulunamadı. Filtreler: close > EMA50, EMA12 > EMA50, 40 ≤ RSI ≤ 75, RVOL ≥ 1.2, XU100 > EMA50 (2 gün).")
            
            if veri_yok_v3:
                st.warning("⚠️ Veri alınamayan: " + ", ".join(k for k, _ in veri_yok_v3[:10]))
                if len(veri_yok_v3) > 10:
                    st.caption(f"... (+{len(veri_yok_v3) - 10}) daha")

    st.markdown("---")
    st.subheader("📥 v3 Pozisyon Kaydı (Fiba'da alış yaptıktan sonra buraya ekleyin)")
    st.caption("Kaydedilen v3 pozisyonları, uyari.py'deki 'v3_pozisyon_kontrol' tarafından izlenir: +2R kısmi çıkış, "
               "maliyet stopu ve EMA25 izleme uyarıları Telegram'a gönderilir.")
    
    try:
        pf_v3 = A.portfoy_yukle(PORTFOY_YOLU)
        islemler_v3 = pf_v3.get("islemler", [])
        poz_v3, _, _ = A.portfoy_hesapla(islemler_v3)
        acik_v3 = {k_: v_ for k_, v_ in poz_v3.items() if v_["lot"] > 0}
        
        v3_acik = []
        for k_, v_ in acik_v3.items():
            for t_ in sorted([x for x in islemler_v3 if x["kod"] == k_], key=lambda x: (str(x["tarih"]), int(x["id"]))):
                if t_["yon"] == "AL" and t_.get("strategy") == "v3":
                    v3_acik.append((k_, v_, t_))
                    break
        
        if v3_acik:
            st.markdown("#### Mevcut v3 Pozisyonları")
            satir_v3_acik = []
            for k_, v_, t_ in v3_acik:
                satir_v3_acik.append({
                    "Hisse": k_,
                    "Lot": v_["lot"],
                    "Giriş (TL)": round(t_["fiyat"], 2),
                    "Stop (TL)": round(t_.get("stop", 0), 2),
                    "ATR": round(t_.get("atr", 0), 2),
                    "Risk (TL)": round(v_["lot"] * t_.get("risk", 0), 2),
                    "Kısmi Çıkış": "Evet" if t_.get("partial_exited") else "Hayır",
                    "Gün": t_.get("days_held", 0),
                })
            st.dataframe(pd.DataFrame(satir_v3_acik), hide_index=True)
        else:
            st.info("Henüz portföyde v3 stratejisine ait açık pozisyon yok.")
    except Exception as e_:
        st.warning(f"Portföy okunamadı: {e_}")
        pf_v3 = {"islemler": [], "hedefler": {}}
        islemler_v3 = []
        hedefler_v3 = {}
    
    with st.expander("➕ Yeni v3 Pozisyonu Kaydet", expanded=not v3_acik):
        with st.form("v3_pf_islem", clear_on_submit=True):
            f1, f2, f3, f4 = st.columns(4)
            kod_v3 = f1.selectbox("Hisse kodu", sorted(set(BIST_KODLARI) | set(st.session_state.hisse_listesi) | {t_["kod"] for t_ in islemler_v3}), index=None, accept_new_options=True, placeholder="Kod yazın...")
            kod_v3 = kod_v3 or ""
            yon_v3 = f2.radio("Yön", ["AL", "SAT"], horizontal=True, index=0)
            lot_v3 = f3.number_input("Lot", min_value=1, value=100, step=1, key="v3_lot")
            fiyat_v3 = f4.text_input("Fiyat (TL)", help="312,50 veya 312.50", key="v3_fiyat")
            
            g1, g2, g3, g4 = st.columns(4)
            tarih_v3 = g1.date_input("Tarih", value=bugun_tr, key="v3_tarih")
            kom_v3 = g2.number_input("Komisyon + kayma % (tek yön)", 0.0, 2.0, float(maliyet_yuzde), 0.01, key="v3_kom")
            stop_v3 = g3.text_input("Stop (TL)", help="v3 için Entry − 1,5×ATR14 önerilir", key="v3_stop")
            atr_v3 = g4.text_input("ATR14 (TL)", help="Günlük ATR14 değeri", key="v3_atr")
            
            v3_gonder = st.form_submit_button("Kaydet (v3 stratejisi olarak)", type="primary")
            
            if v3_gonder:
                kod_t = kod_v3.strip().upper().replace(".IS", "")
                fiyat_t = A.sayi_oku(fiyat_v3)
                stop_t = A.sayi_oku(stop_v3) if stop_v3.strip() else None
                atr_t = A.sayi_oku(atr_v3) if atr_v3.strip() else None
                risk_t = round(fiyat_t - stop_t, 2) if (fiyat_t and stop_t) else None
                
                hatalar_v3 = []
                if not kod_t:
                    hatalar_v3.append("Hisse kodu boş.")
                if fiyat_t is None:
                    hatalar_v3.append("Fiyat okunamadı (örn. 312,50).")
                if stop_g_v3 := stop_v3.strip():
                    if stop_t is None:
                        hatalar_v3.append("Stop okunamadı.")
                if tarih_v3 > bugun_tr:
                    hatalar_v3.append("Tarih gelecekte olamaz.")
                
                if not hatalar_v3:
                    yeni_v3 = {
                        "id": max([t["id"] for t in islemler_v3], default=0) + 1,
                        "tarih": tarih_v3.isoformat(),
                        "kod": kod_t,
                        "yon": yon_v3,
                        "lot": int(lot_v3),
                        "fiyat": round(fiyat_t, 2),
                        "komisyon": kom_v3 / 100,
                        "strategy": "v3",
                        "entry": round(fiyat_t, 2),
                        "stop": round(stop_t, 2) if stop_t else None,
                        "atr": round(atr_t, 2) if atr_t else None,
                        "risk": round(risk_t, 4) if risk_t else None,
                        "reached_1r": False,
                        "partial_exited": False,
                        "days_held": 0,
                    }
                    hatalar_v3 += A.portfoy_hesapla(islemler_v3 + [yeni_v3])[2]
                    if hatalar_v3:
                        for h_ in hatalar_v3:
                            st.error(h_)
                    else:
                        islemler_v3.append(yeni_v3)
                        if stop_t:
                            hedefler_v3.setdefault(kod_t, {})
                            hedefler_v3[kod_t]["stop"] = stop_t
                            hedefler_v3[kod_t]["v3_state"] = "open"
                        pf_kaydet()
                        st.success(f"Kaydedildi: {kod_t} AL {int(lot_v3)} lot @ {fiyat_t:.2f} TL (v3 stratejisi)")
                        st.rerun()
                else:
                    for h_ in hatalar_v3:
                        st.error(h_)

"""app.py'ye grafik_guncel bağlantısını ekler (4 satır). Tekrar çalıştırmak zararsızdır."""
import py_compile
import sys

EKLER = [
    ("import analiz as A", "import grafik_guncel"),
    ("    df_g = veri_cek(secili_hisse, p, i)", "    df_g = grafik_guncel.grafik_hazirla(df_g, secili_hisse, i)"),
    ('    html = HTML_PLAN.replace("__LW__", LW_URL).replace("__DATA__", json.dumps(veri))',
     "    html = grafik_guncel.fiyat_cizgisi(html)"),
    ('    html = HTML_SABLON.replace("__LW__", LW_URL).replace("__DATA__", json.dumps(veri))',
     "    html = grafik_guncel.fiyat_cizgisi(html)"),
]


def main():
    with open("app.py", encoding="utf-8", newline="") as f:
        metin = f.read()
    if "import grafik_guncel" in metin:
        print("Yama zaten uygulanmis.")
        return 0
    nl = "\r\n" if "\r\n" in metin else "\n"
    satirlar = metin.split(nl)
    for aranan, eklenen in EKLER:
        yerler = [n for n, s in enumerate(satirlar) if s == aranan or s.startswith(aranan + " ")]
        if len(yerler) != 1:
            print(f"HATA: app.py degismis, satir bulunamadi: {aranan.strip()}")
            return 1
        satirlar.insert(yerler[0] + 1, eklenen)
    yeni = nl.join(satirlar)
    compile(yeni, "app.py", "exec")
    with open("app.py", "w", encoding="utf-8", newline="") as f:
        f.write(yeni)
    py_compile.compile("app.py", doraise=True)
    print("app.py guncellendi ve derleme kontrolunden gecti.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

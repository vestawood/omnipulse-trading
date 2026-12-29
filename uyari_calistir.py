"""uyari.py'yi seans kilidiyle çalıştırır. Kullanım: python uyari_calistir.py [--once | --test | ...]"""
import sys

import seans
import uyari

_gonder = uyari.Telegram.gonder
_komut_isle = uyari.komut_isle
_komut = {"calisiyor": False, "cevap_bekliyor": False}


def kilitli_gonder(self, metin, chat_id=None):
    """Seans dışında yalnızca elle tetiklenen mesajlar ve Telegram komut cevapları gider."""
    cevap = _komut["cevap_bekliyor"]
    _komut["cevap_bekliyor"] = False
    if not (cevap or _komut["calisiyor"] or seans.seans_acik() or seans.elle_tetiklendi()):
        uyari.log("Seans dışı (TSİ hafta içi 09:55–18:15): Telegram mesajı gönderilmedi.")
        return False
    return _gonder(self, metin, chat_id)


def elle_komut_isle(*args, **kwargs):
    """Kullanıcının Telegram'dan yazdığı komut ve cevabı elle tetikleme sayılır."""
    _komut["calisiyor"] = True
    try:
        sonuc = _komut_isle(*args, **kwargs)
        _komut["cevap_bekliyor"] = bool(sonuc)
        return sonuc
    except Exception:
        _komut["cevap_bekliyor"] = True  # hata bildirimi de komutun cevabıdır
        raise
    finally:
        _komut["calisiyor"] = False


uyari.Telegram.gonder = kilitli_gonder
uyari.komut_isle = elle_komut_isle

if __name__ == "__main__":
    sys.exit(uyari.main())

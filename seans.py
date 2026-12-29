"""Borsa İstanbul seans kilidi: otomatik Telegram mesajları yalnızca hafta içi 09:55–18:15 (TSİ) gider."""
import os
import sys
from datetime import datetime, time
from zoneinfo import ZoneInfo

ISTANBUL = ZoneInfo("Europe/Istanbul")
ACILIS, KAPANIS = time(9, 55), time(18, 15)
ELLE_BAYRAKLARI = {"--test", "--simdi", "--aday-gonder", "--ozet-gonder"}


def seans_acik(an=None):
    an = an.astimezone(ISTANBUL) if an else datetime.now(ISTANBUL)
    saat = an.time().replace(second=0, microsecond=0)
    return an.weekday() < 5 and ACILIS <= saat <= KAPANIS


def elle_tetiklendi(argv=None, ortam=None):
    argv = sys.argv if argv is None else argv
    ortam = os.environ if ortam is None else ortam
    return ortam.get("GITHUB_EVENT_NAME") == "workflow_dispatch" or bool(ELLE_BAYRAKLARI & set(argv))

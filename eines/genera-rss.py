#!/usr/bin/env python3
"""Escriu podcast.xml i videos.xml a partir dels fitxers de serveis/web/public/fitxers/.

La mida (length) i la durada es llegeixen dels fitxers reals, així sempre coincideixen.
Necessita ffprobe a l'ordinador. Ús: python3 eines/genera-rss.py
"""
import subprocess
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

PUBLIC = Path(__file__).resolve().parent.parent / "serveis" / "web" / "public"
BASE = "http://localhost:8081"
CET = timezone(timedelta(hours=1))


def durada(fitxer):
    segons = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(fitxer)], text=True))
    s = round(segons)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def item(titol, descripcio, nom, tipus, data):
    fitxer = PUBLIC / "fitxers" / nom
    return f"""    <item>
      <title>{escape(titol)}</title>
      <description>{escape(descripcio)}</description>
      <guid isPermaLink="false">colla-lab-{nom}</guid>
      <pubDate>{format_datetime(data)}</pubDate>
      <enclosure url="{BASE}/fitxers/{nom}" length="{fitxer.stat().st_size}" type="{tipus}"/>
      <itunes:duration>{durada(fitxer)}</itunes:duration>
    </item>"""


def canal(titol, descripcio, items):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>{escape(titol)}</title>
    <link>{BASE}/</link>
    <description>{escape(descripcio)}</description>
    <language>ca</language>
    <itunes:author>La colla</itunes:author>
    <itunes:category text="Leisure"/>
    <itunes:explicit>false</itunes:explicit>
{chr(10).join(items)}
  </channel>
</rss>
"""


podcast = canal("Podcast de la colla", "Programes gravats de la colla de colla.lab.", [
    item("Episodi 1", "Primer programa del podcast de la colla.", "episodi-1.mp3", "audio/mpeg",
         datetime(2026, 12, 14, 18, 0, tzinfo=CET)),
    item("Episodi 2", "Segon programa del podcast de la colla.", "episodi-2.mp3", "audio/mpeg",
         datetime(2026, 12, 15, 18, 0, tzinfo=CET)),
])
videos = canal("Vídeos de la colla", "Canal de vídeo de la colla (MP4, H.264 + AAC, 1280x720).", [
    item("Vídeo de presentació", "Vídeo de la colla convertit a MP4 de 1280x720.", "video.mp4", "video/mp4",
         datetime(2026, 12, 15, 19, 0, tzinfo=CET)),
])

(PUBLIC / "podcast.xml").write_text(podcast, encoding="utf-8")
(PUBLIC / "videos.xml").write_text(videos, encoding="utf-8")
print("podcast.xml i videos.xml generats")

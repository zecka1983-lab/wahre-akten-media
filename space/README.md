# Weltraum- und Technik-Shorts (deutsch, TikTok, 9:16)

Regeln: nur freie Aufnahmen (NASA, DVIDS, ESA mit Namensnennung), keine SpaceX-Streams, keine Senderbeiträge, keine NASA-Logos.
Stimme: ElevenLabs „Helmut". 61–75 s, Hook im ersten Satz, Frage am Ende, keine Musik.
Veröffentlichung erst nach Freigabe; Upload macht der Kontoinhaber selbst.

Stil: ohne Filmeffekt, ein Wort pro Untertitel (Bebas Neue, Schlüsselwörter rot), große Zahlen als Einblendung.

## Voyager 1 (Testvideo)
- Quelle der Fakten: https://science.nasa.gov/blogs/voyager/2026/12/22/nasas-voyager-1-returns-science-data-to-earth-again/
- Animationen: NASA's Goddard Space Flight Center, SVS 15120 (https://science.nasa.gov/svs/how-far-away-is-voyager-1-one-light-day-explained/)
- Fotos: images.nasa.gov PIA23795, PIA21732, PIA21746, PIA21741 (NASA/JPL-Caltech)
- Bauen: `python3 tts.py`, dann `python3 build.py <ausgabe.mp4>` im Arbeitsordner mit `vid/`, `up/`, `fonts/` (Schriften aus Branch `videos`, `tools/fonts`).

## Artemis II (zweites Testvideo)
- Echte Aufnahmen von images.nasa.gov, keine Schwenks oder Zooms. Bauen: Ordner `a2/` und `fonts/`, dann `tts.py` und `build.py <ausgabe.mp4>`.
- Zahlen: NASA (406.771 km = 252.756 Meilen, Rückkehr ca. 39.700 km/h, Hitzeschild ca. 2.700 °C); Start 1. April 2026, Wasserung 10. April 2026.
- IDs: KSC-20260401-MH-FMX01-Artemis_II_Liftoff_Slowmotion_WON_M19827_1, KSC-04012026-C4829, art002m1200912222_Liftoff_1,
  art002m1200912239A_Core-Seperation_SAW1, art002m1200912231A_SAJ-Jettison_SAW2, art002m1200920156_ICPS-Separation_2,
  art002m1200970119, art002m1200962241_Goodnight-Earth_mp4, GOPR1149, GP011149, "A2 chutes to splashdown"

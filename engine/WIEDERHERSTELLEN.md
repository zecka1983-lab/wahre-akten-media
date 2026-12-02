# Wiederherstellung in einer neuen Claude-Code-Sitzung

Teile 01–06 in den Chat hochladen, dann Claude sagen:
"Entpacke alle Archive ins Scratchpad und lies WIEDERHERSTELLEN.md und STYLE_GUIDE.md."

## Für Claude
1. Alle `0*_*.tar.gz` ins Scratchpad entpacken (`tar -xzf`), ggf. geteilte Teile vorher mit `cat teil_* > x.tar.gz` zusammenfügen.
2. Alte Pfade ersetzen: in allen *.py/*.sh/*.js/*.html den String
   `/tmp/claude-0/-home-user/5bc2b4ad-0696-5045-9f5b-9a4890501907/scratchpad/` durch das neue Scratchpad ersetzen
   (`grep -rl ALT . | xargs sed -i "s#ALT#NEU#g"`).
3. Abhängigkeiten: `pip install edge-tts soundfile opencv-python-headless==4.10.0.84 piper-tts`; torch nur für upscale.py.
   Playwright/Chromium ist vorinstalliert. Real-ESRGAN-Modell fehlt (models/RealESRGAN_x4plus.pth neu laden).
4. Kartentiles (tiles_sat / tiles_style) fehlen absichtlich: `node render.js collect` und dann
   `python3 render_sat.py tiles.txt tiles_sat` (bzw. render_sat_sj.py in pv8) im jeweiligen Projekt ausführen.
5. Verbindungen: ElevenLabs (Netzwerk-Secret xi-api-key), Cloudflare FLUX (Account 3b091f6fdd71db745f5d0c98e8178368),
   Pixabay (Umgebungsvariable PIXABAY_KEY).

## Projekte
- pv8/  – Schweinekrieg (Karte + Countryballs), Engine: scene.html, make_video.sh, audio_mix.py, build_audio_el.py
- li3/  – Liechtenstein (build.py baut scene.html aus li2 + pv8 + li3_scene.js)
- sa1/  – Sarajevo 1914 (build.py, sa_scene.js + sa_fx.js)
- rich/ – Top 5 reichste Menschen (Foto-Montage-Engine: build.py + rich_scene.js, faces.py, facecheck.js)
- pilot/sprites – alle Figuren; pilot/gen_*.py – FLUX-Generierung; pilot/cutout.py – Freistellen
- STYLE_GUIDE.md – genehmigter Stil

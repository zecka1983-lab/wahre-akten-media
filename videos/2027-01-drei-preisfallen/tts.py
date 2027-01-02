"""Voiceover with per-character timestamps. Usage: python3 tts.py OUTDIR"""
import base64, json, sys, urllib.request, pathlib
out = pathlib.Path(sys.argv[1]); here = pathlib.Path(__file__).parent
body = json.dumps({"text": (here / "script.txt").read_text().strip(), "model_id": "eleven_multilingual_v2",
    "voice_settings": {"stability": 0.4, "similarity_boost": 0.75, "style": 0.3, "speed": 1.05}}).encode()
# In the cloud session the proxy injects the real key; elsewhere set ELEVENLABS_API_KEY.
import os
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/xouqnknI7nCiPaJ9gwt8/with-timestamps?output_format=mp3_44100_128",
    data=body, headers={"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "x" * 32)})
d = json.load(urllib.request.urlopen(req, timeout=300))
(out / "voice.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
(out / "align.json").write_text(json.dumps(d["alignment"]))
print("seconds", d["alignment"]["character_end_times_seconds"][-1])

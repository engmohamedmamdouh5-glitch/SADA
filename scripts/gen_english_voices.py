"""Generate 4 English Kokoro samples for SADA via Pendrokar/Kokoro-TTS Space API."""
import os, sys, time, shutil, subprocess
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
os.environ["no_proxy"] = "localhost,127.0.0.1"
from gradio_client import Client

SPACE = "Pendrokar/Kokoro-TTS"
TEXT = "Welcome to SADA, your voice in every dialect, with one click."
VOICES = ["af_heart", "af_bella", "am_adam", "am_michael"]
OUT = os.path.expanduser("~/workspace/sada-voice-samples-en")
os.makedirs(OUT, exist_ok=True)

client = Client(SPACE, httpx_kwargs={"timeout": 180})
print("Connected to", SPACE, flush=True)

def gen(voice, tries=0):
    try:
        result = client.predict(TEXT, voice, 1.0, api_name="/predict")
        return result
    except Exception as e:
        msg = str(e)
        if ("quota" in msg.lower() or "ZeroGPU" in msg or "limit" in msg.lower()) and tries < 8:
            wait = 30 + tries * 15
            print(f"  quota hit for {voice}, waiting {wait}s (try {tries+1})", flush=True)
            time.sleep(wait)
            return gen(voice, tries + 1)
        raise

for voice in VOICES:
    out_mp3 = os.path.join(OUT, f"{voice}.mp3")
    if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1000:
        print(f"SKIP {voice} (exists)", flush=True)
        continue
    print(f"Generating {voice} ...", flush=True)
    result = gen(voice)
    # result is a filepath (wav) returned by the Space
    src = result if isinstance(result, str) else result[0]
    print(f"  got {src}", flush=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-codec:a", "libmp3lame", "-q:a", "4", out_mp3], check=True)
    print(f"  saved {out_mp3} ({os.path.getsize(out_mp3)} bytes)", flush=True)

print("DONE", flush=True)

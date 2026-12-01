import os, shutil, time, sys, subprocess, json
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
os.environ["no_proxy"] = "localhost,127.0.0.1"

from gradio_client import Client

TEXT = "أهلاً بكم في صدى، صوتك بكل اللهجات وبضغطة واحدة."
OUT_DIR = "/home/hatch/workspace/sada-voice-samples"
os.makedirs(OUT_DIR, exist_ok=True)

# 3 female + 3 male (Yasmin + Mohammed required)
VOICES = ["Hanan", "Rana", "Sarah", "Yara", "Ali", "Hassan", "Mahmoud", "Mostafa", "Ramy", "Shaker", "Tareq", "Yehia", "Youssef"]

client = Client("mohammedaly22/VoiceTut-TTS",
                httpx_kwargs={"timeout": 180})

results = {}

def ffprobe_dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

def wav_level(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "volumedetect",
                        "-vn", "-sn", "-dn", "-f", "null", "/dev/null"],
                       capture_output=True, text=True)
    mean = maxv = None
    for line in r.stderr.splitlines():
        if "mean_volume" in line:
            mean = line.strip()
        if "max_volume" in line:
            maxv = line.strip()
    return mean, maxv

for speaker in VOICES:
    wav_out = os.path.join(OUT_DIR, f"{speaker.lower()}.wav")
    mp3_out = os.path.join(OUT_DIR, f"{speaker.lower()}.mp3")
    if os.path.isfile(mp3_out):
        print(f"{speaker}: already exists, skipping", flush=True)
        results[speaker] = "skipped-existing"
        continue
    done = False
    last_err = None
    for attempt in range(1, 9):
        try:
            print(f"[{speaker}] attempt {attempt}...", flush=True)
            t0 = time.time()
            result = client.predict(
                text=TEXT,
                language="arz",
                voice_mode="builtin",
                speaker=speaker,
                ref_audio=None,
                ref_text=None,
                num_step=32,
                guidance=2.0,
                speed=0.9,
                normalize=True,
                api_name="/synthesize",
            )
            audio_path = result[0]
            if not os.path.isfile(audio_path):
                raise RuntimeError(f"result[0] not a file: {audio_path!r} (result={result!r})")
            shutil.copy(audio_path, wav_out)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_out,
                            "-codec:a", "libmp3lame", "-q:a", "3", mp3_out],
                           check=True)
            dur = ffprobe_dur(mp3_out)
            mean, maxv = wav_level(wav_out)
            print(f"[{speaker}] OK in {time.time()-t0:.1f}s — mp3 {os.path.getsize(mp3_out)} bytes, "
                  f"dur {dur:.2f}s, {mean} | {maxv}", flush=True)
            results[speaker] = {"mp3": mp3_out, "duration": dur,
                                "attempts": attempt}
            done = True
            break
        except Exception as e:
            last_err = e
            print(f"[{speaker}] attempt {attempt} FAILED: {repr(e)[:300]}", flush=True)
            time.sleep(15)
    if not done:
        print(f"[{speaker}] ALL ATTEMPTS FAILED: {repr(last_err)[:300]}", flush=True)
        results[speaker] = {"error": repr(last_err)[:300]}

print("\n=== SUMMARY ===")
print(json.dumps(results, ensure_ascii=False, indent=2))

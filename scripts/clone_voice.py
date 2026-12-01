import os, shutil, time, sys
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
os.environ["no_proxy"] = "localhost,127.0.0.1"

from gradio_client import Client, handle_file

TEXT = "أهلاً بيكم، أنا محمد، وده صوتي بالذكاء الاصطناعي، جرّبوه وقولولي رأيكم."
REF = "/home/hatch/workspace/voice-clone-mohammed/mohammed-ref-10s.wav"
OUT_DIR = "/home/hatch/workspace/voice-clone-mohammed"

client = Client("mohammedaly22/VoiceTut-TTS",
                httpx_kwargs={"timeout": 180})

last_err = None
for attempt in range(1, 4):
    try:
        print(f"Attempt {attempt}: calling /synthesize (clone mode)...", flush=True)
        t0 = time.time()
        result = client.predict(
            text=TEXT,
            language="arz",
            voice_mode="clone",
            speaker=None,
            ref_audio=handle_file(REF),
            ref_text=None,
            num_step=32,
            guidance=2.0,
            speed=1.0,
            normalize=True,
            api_name="/synthesize",
        )
        print(f"Done in {time.time()-t0:.1f}s")
        print("Result type:", type(result), "len:", len(result) if hasattr(result, "__len__") else "?")
        print("Result[0]:", result[0])
        print("Result[1]:", result[1])
        audio_path = result[0]
        # gradio_client returns a local temp path for the audio file
        wav_out = os.path.join(OUT_DIR, "mohammed-clone-test.wav")
        if os.path.isfile(audio_path):
            shutil.copy(audio_path, wav_out)
            print("Saved:", wav_out, os.path.getsize(wav_out), "bytes")
        else:
            print("ERROR: result[0] is not a file path:", audio_path)
            sys.exit(1)
        break
    except Exception as e:
        last_err = e
        print(f"Attempt {attempt} failed: {repr(e)[:500]}", flush=True)
        time.sleep(5)
else:
    print("ALL ATTEMPTS FAILED. Last error:", repr(last_err))
    sys.exit(1)

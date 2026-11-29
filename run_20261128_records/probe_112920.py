import sys
import subprocess
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding="utf-8")

AUDIO = r"G:\My Drive\antigravity\audio_records\REC_261128_112920.m4a"
OUT_WAV = r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\run_20261128_records\probe_1129.wav"

cmd = [
    "ffmpeg", "-y", "-ss", "30", "-i", AUDIO, "-t", "30",
    "-ar", "16000", "-ac", "1", OUT_WAV
]
subprocess.run(cmd, check=True, capture_output=True)

model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=6)
segments, info = model.transcribe(
    OUT_WAV,
    language="vi",
    vad_filter=False,
    condition_on_previous_text=False
)

print(f"Probe 11:29 audio (30s):")
for s in segments:
    print(f"[{s.start:.1f}->{s.end:.1f}] {s.text}")

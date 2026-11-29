import sys
import subprocess
from pathlib import Path

AUDIO = r"G:\My Drive\antigravity\audio_records\REC_261128_093123.m4a"
OUT_WAV = r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\run_20261128_records\slice_10m.wav"

# Extract 30 seconds at 10:00 (600s to 630s)
cmd = [
    "ffmpeg", "-y", "-ss", "600", "-i", AUDIO, "-t", "30",
    "-ar", "16000", "-ac", "1", OUT_WAV
]
subprocess.run(cmd, check=True, capture_output=True)

from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(OUT_WAV, language="vi", vad_filter=False, condition_on_previous_text=False)

print(f"Slice 600s-630s transcript (vad_filter=False):")
for s in segments:
    print(f"[{s.start:.1f}->{s.end:.1f}] {s.text}")

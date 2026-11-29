import sys
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding="utf-8")

print("Loading large-v3-turbo...")
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=6)
segments, info = model.transcribe(
    r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\run_20261128_records\slice_10m.wav",
    language="vi",
    vad_filter=False,
    condition_on_previous_text=False,
    initial_prompt="TS. Trương Thị Lan Anh, Authentic Leadership and Followership, leader, follower."
)
print("large-v3-turbo slice transcript:")
for s in segments:
    print(f"[{s.start:.1f}->{s.end:.1f}] {s.text}")

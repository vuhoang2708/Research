import sys
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding="utf-8")

print("Loading model...")
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=6)

print("Testing clip 120-180 with condition_on_previous_text=False, threshold=0.2...")
segments, info = model.transcribe(
    r"G:\My Drive\antigravity\audio_records\REC_261128_093123.m4a",
    language="vi",
    condition_on_previous_text=False,
    vad_filter=True,
    vad_parameters=dict(threshold=0.2, min_silence_duration_ms=500),
    clip_timestamps="120,180"
)

found = False
for s in segments:
    found = True
    print(f"[{s.start:.1f}->{s.end:.1f}] {s.text}")

if not found:
    print("No speech detected in clip 120-180")

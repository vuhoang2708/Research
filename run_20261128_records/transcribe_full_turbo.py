import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

AUDIO_DIR = Path(r"G:\My Drive\antigravity\audio_records")
OUTPUT_DIR = Path(r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\run_20261128_records")

TARGET_FILES = [
    "REC_261128_093123.m4a",
    "REC_261128_100345.m4a",
    "REC_261128_102831.m4a",
    "REC_261128_103132.m4a",
    "REC_261128_104404.m4a",
    "REC_261128_112920.m4a",
]

INITIAL_PROMPT = (
    "Hội thảo OB in Practice 2026: Authentic Leadership and Followership - Lãnh đạo chân thật và Lòng tin của người phụng sự. "
    "Diễn giả: TS. Trương Thị Lan Anh (HCMUT, IMT), Ms. Yến Lê (VAL), Mr. Trần Thế Trung (KOG, Digibird). "
    "Thuật ngữ: leader, follower, followership, Kelley, Chaleff, Brené Brown, vulnerability, Success Trap, Status Trap, "
    "hiệu ứng quả dưa hấu, phông bạt, VUCA, BANI, Trusted Partnership, Be Water, Jim Collins, chiếc cửa sổ và chiếc gương."
)


def format_timestamp(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print("=== BẮT ĐẦU BÓC BĂNG FULL 6 TỆP AUDIO (large-v3-turbo, int8) ===", flush=True)
    print(f"Bắt đầu lúc: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)

    from faster_whisper import WhisperModel

    t0 = time.time()
    model = WhisperModel(
        "large-v3-turbo",
        device="cpu",
        compute_type="int8",
        cpu_threads=8,
        num_workers=1,
    )
    print(f"Nạp mô hình large-v3-turbo xong trong {time.time() - t0:.2f}s", flush=True)

    manifest = {
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "model": "large-v3-turbo",
        "compute_type": "int8",
        "device": "cpu",
        "beam_size": 1,
        "condition_on_previous_text": False,
        "vad_filter": True,
        "vad_threshold": 0.15,
        "files": [],
    }

    total_start = time.time()

    for idx, fname in enumerate(TARGET_FILES, 1):
        fpath = AUDIO_DIR / fname
        if not fpath.exists():
            print(f"[{idx}/{len(TARGET_FILES)}] THIẾU TỆP: {fname}", flush=True)
            continue

        stem = fpath.stem
        json_out = OUTPUT_DIR / f"transcript_full_{stem}.json"
        txt_out = OUTPUT_DIR / f"transcript_full_{stem}.txt"

        print(f"\n[{idx}/{len(TARGET_FILES)}] Đang bóc băng: {fname}...", flush=True)
        t_file = time.time()

        segments_gen, info = model.transcribe(
            str(fpath),
            language="vi",
            beam_size=1,
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters=dict(threshold=0.15, min_silence_duration_ms=500),
            no_speech_threshold=0.6,
            initial_prompt=INITIAL_PROMPT,
        )

        print(
            f"  Thời lượng: {format_timestamp(info.duration)} | Ngôn ngữ: {info.language} ({info.language_probability:.2f})",
            flush=True,
        )

        segments_data = []
        text_lines = []
        last_report = time.time()

        for seg in segments_gen:
            txt = seg.text.strip()
            if not txt:
                continue
            seg_dict = {
                "id": seg.id,
                "start": round(seg.start, 2),
                "end": round(seg.end, 2),
                "text": txt,
                "avg_logprob": round(seg.avg_logprob, 3),
                "no_speech_prob": round(seg.no_speech_prob, 3),
            }
            segments_data.append(seg_dict)
            text_lines.append(f"[{format_timestamp(seg.start)} -> {format_timestamp(seg.end)}] {txt}")

            if time.time() - last_report >= 60:
                print(
                    f"  ...{fname}: {format_timestamp(seg.end)} / {format_timestamp(info.duration)} ({len(segments_data)} câu)",
                    flush=True,
                )
                last_report = time.time()

        elapsed = time.time() - t_file
        print(
            f"  Hoàn tất {fname} trong {elapsed/60:.1f} phút ({len(segments_data)} câu)",
            flush=True,
        )

        payload = {
            "file_name": fname,
            "model": "large-v3-turbo",
            "duration_seconds": round(info.duration, 2),
            "duration_formatted": format_timestamp(info.duration),
            "processing_time_seconds": round(elapsed, 2),
            "total_segments": len(segments_data),
            "sha256": sha256_file(fpath),
            "segments": segments_data,
        }

        json_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        txt_out.write_text(
            f"FULL TRANSCRIPT (large-v3-turbo): {fname}\n"
            f"Thời lượng: {format_timestamp(info.duration)} | Số đoạn: {len(segments_data)}\n"
            + "=" * 60 + "\n\n"
            + "\n".join(text_lines)
            + "\n",
            encoding="utf-8",
        )

        manifest["files"].append(
            {
                "name": fname,
                "duration": round(info.duration, 2),
                "segments_count": len(segments_data),
                "processing_seconds": round(elapsed, 2),
                "json_file": str(json_out),
                "txt_file": str(txt_out),
            }
        )

    total_elapsed = time.time() - total_start
    manifest["total_processing_seconds"] = round(total_elapsed, 2)
    manifest_path = OUTPUT_DIR / "manifest_full_turbo.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n=== HOÀN TẤT TOÀN BỘ 6 TỆP TRONG {total_elapsed/60:.1f} PHÚT ===", flush=True)


if __name__ == "__main__":
    main()

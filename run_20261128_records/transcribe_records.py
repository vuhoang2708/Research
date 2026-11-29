import sys
import os
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime, timezone

# Windows CLI UTF-8 configuration
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

AUDIO_DIR = Path(r"G:\My Drive\antigravity\audio_records")
OUTPUT_DIR = Path(r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\run_20261128_records")

TARGET_FILES = [
    "REC_261128_093123.m4a",
    "REC_261128_100345.m4a",
    "REC_261128_102831.m4a",
    "REC_261128_103132.m4a",
    "REC_261128_104404.m4a",
]

INITIAL_PROMPT = (
    "Hội thảo Authentic Leadership & Followership. "
    "Diễn giả: TS. Trương Thị Lan Anh (Khoa QLCN ĐH Bách Khoa TP.HCM, IMT), "
    "Ms. Yến Lê (Head of Strategic HRBP & Talent Management, Vietnam Agribusiness Ltd.), "
    "Mr. Trần Thế Trung (L&OD, BOD Digibird Co, Giám đốc L&OD KOG). "
    "Chủ đề: Lãnh đạo đích thực, Người đi theo, phong cách lãnh đạo, lòng can đảm, văn hóa doanh nghiệp, HR."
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
    print(f"=== BẮT ĐẦU BÓC BĂNG 5 TỆP AUDIO REC_261128 ===", flush=True)
    print(f"Thời gian bắt đầu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
    print(f"Thư mục nguồn: {AUDIO_DIR}", flush=True)
    print(f"Thư mục đích: {OUTPUT_DIR}", flush=True)

    from faster_whisper import WhisperModel

    print("Đang nạp mô hình faster-whisper-small (CPU, int8, 6 threads)...", flush=True)
    t0_model = time.time()
    model = WhisperModel(
        "small",
        device="cpu",
        compute_type="int8",
        cpu_threads=6,
        num_workers=1
    )
    print(f"Nạp mô hình hoàn tất trong {time.time() - t0_model:.2f}s", flush=True)

    manifest = {
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "model": "small",
        "compute_type": "int8",
        "device": "cpu",
        "vad_filter": True,
        "files": []
    }

    total_start = time.time()

    for idx, fname in enumerate(TARGET_FILES, 1):
        fpath = AUDIO_DIR / fname
        if not fpath.exists():
            print(f"[{idx}/{len(TARGET_FILES)}] LỖI: Tệp {fname} không tồn tại!", flush=True)
            continue

        file_size_mb = fpath.stat().st_size / (1024 * 1024)
        print(f"\n[{idx}/{len(TARGET_FILES)}] Đang xử lý: {fname} ({file_size_mb:.2f} MB)...", flush=True)
        t_file_start = time.time()

        segments_generator, info = model.transcribe(
            str(fpath),
            language="vi",
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500),
            beam_size=5,
            initial_prompt=INITIAL_PROMPT
        )

        print(f"  Thời lượng âm thanh nhận diện: {format_timestamp(info.duration)} (Ngôn ngữ: {info.language}, xác suất: {info.language_probability:.2f})", flush=True)

        segments_data = []
        text_lines = []

        last_report = time.time()
        for seg in segments_generator:
            seg_dict = {
                "id": seg.id,
                "start": round(seg.start, 2),
                "end": round(seg.end, 2),
                "text": seg.text.strip(),
                "avg_logprob": round(seg.avg_logprob, 3),
                "no_speech_prob": round(seg.no_speech_prob, 3)
            }
            segments_data.append(seg_dict)
            time_str = f"[{format_timestamp(seg.start)} -> {format_timestamp(seg.end)}]"
            text_lines.append(f"{time_str} {seg.text.strip()}")

            if time.time() - last_report > 15:
                print(f"  ...tiến độ: {format_timestamp(seg.end)} / {format_timestamp(info.duration)}", flush=True)
                last_report = time.time()

        elapsed = time.time() - t_file_start
        print(f"  Hoàn tất {fname} trong {elapsed:.1f}s (tốc độ: {info.duration / elapsed:.2f}x thời gian thực)", flush=True)

        stem = fpath.stem
        json_out = OUTPUT_DIR / f"transcript_{stem}.json"
        txt_out = OUTPUT_DIR / f"transcript_{stem}.txt"

        payload = {
            "file_name": fname,
            "duration_seconds": round(info.duration, 2),
            "duration_formatted": format_timestamp(info.duration),
            "language": info.language,
            "language_probability": round(info.language_probability, 3),
            "processing_time_seconds": round(elapsed, 2),
            "total_segments": len(segments_data),
            "sha256": sha256_file(fpath),
            "segments": segments_data
        }

        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        with open(txt_out, "w", encoding="utf-8") as f:
            f.write(f"BẢN GHI ÂM: {fname}\n")
            f.write(f"Thời lượng: {format_timestamp(info.duration)} ({info.duration:.1f}s)\n")
            f.write(f"Tổng số phân đoạn: {len(segments_data)}\n")
            f.write("=" * 60 + "\n\n")
            f.write("\n".join(text_lines))
            f.write("\n")

        manifest["files"].append({
            "name": fname,
            "duration": round(info.duration, 2),
            "duration_formatted": format_timestamp(info.duration),
            "segments_count": len(segments_data),
            "processing_seconds": round(elapsed, 2),
            "json_file": str(json_out),
            "txt_file": str(txt_out)
        })

    total_elapsed = time.time() - total_start
    manifest["total_processing_seconds"] = round(total_elapsed, 2)
    manifest_path = OUTPUT_DIR / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"\n=== TẤT CẢ HOÀN TẤT TRONG {total_elapsed / 60:.2f} PHÚT ===", flush=True)
    print(f"Manifest đã lưu tại: {manifest_path}", flush=True)

if __name__ == "__main__":
    main()

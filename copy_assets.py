import shutil
from pathlib import Path

src_dir = Path(r"C:\Users\vu.hoang\.gemini\antigravity\brain\698e8535-3373-489e-98d0-200c6f4d9605\.user_uploaded")
dest_dir = Path(r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\assets")
dest_dir.mkdir(parents=True, exist_ok=True)

mapping = {
    "media_1795836569408_5d8b78a7.jpg": "speaker_panel.jpg",
    "media_1795837893411_162d43b9.jpg": "speaker_trung_linkedin.jpg",
    "media_1795949902063_9854fc71.jpg": "slide_01_cover.jpg",
    "media_1795949901230_7d4457b3.jpg": "slide_02_aristotle.jpg",
    "media_1795949901567_65f3ebf9.jpg": "slide_03_statistics.jpg",
    "media_1795949902130_52d2b695.jpg": "slide_04_key_messages_1_2.jpg",
    "media_1795949902217_2b49b637.jpg": "slide_05_key_messages_3_4_5.jpg",
    "media_1795949901729_3c6676b4.jpg": "slide_06_followership_matrix.jpg",
    "media_1795949902288_49f5d183.jpg": "slide_06b_matrix_closeup.jpg",
    "media_1795949902378_dbad4387.jpg": "slide_07_grow_star_followers.jpg",
    "media_1795949902762_c7c12e0a.jpg": "slide_08_vuca_bani.jpg",
    "media_1795949902833_043af2a2.jpg": "slide_09_partnership_circles.jpg",
    "media_1795949902462_d0b335aa.jpg": "slide_10_defensive_armors.jpg",
    "media_1795949901866_e0be3b74.jpg": "slide_11_vulnerability_defined.jpg",
    "media_1795949902561_038b4268.jpg": "slide_12_reveal_first_early.jpg",
    "media_1795949902674_7b6b8e93.jpg": "slide_13_action_matrix.jpg",
    "media_1795949901924_13f5f701.jpg": "slide_14_be_water.jpg",
}

for src_name, dest_name in mapping.items():
    src_path = src_dir / src_name
    if src_path.exists():
        shutil.copy2(src_path, dest_dir / dest_name)
        print(f"Copied: {src_name} -> {dest_name}")
    else:
        print(f"Missing: {src_name}")

print(f"Total files in assets: {len(list(dest_dir.iterdir()))}")

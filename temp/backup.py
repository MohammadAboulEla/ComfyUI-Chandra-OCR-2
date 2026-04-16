from huggingface_hub import HfApi, hf_hub_download
from dotenv import load_dotenv
import os

load_dotenv()
TOKEN = os.getenv("HF_WRITE_TOKEN")

# --- CONFIGURATION ---

SOURCE_REPO = "prithivMLmods/chandra-ocr-2-GGUF"
TARGET_REPO = "Makadi86/chandra-ocr-2-GGUF-backup"

FILES_TO_TRANSFER = [
    "chandra-ocr-2.BF16.gguf",
    "chandra-ocr-2.F16.gguf",
    "chandra-ocr-2.F32.gguf",
    "chandra-ocr-2.Q8_0.gguf",
    "chandra-ocr-2.mmproj-bf16.gguf",
    "chandra-ocr-2.mmproj-f16.gguf",
    "chandra-ocr-2.mmproj-f32.gguf",
    "chandra-ocr-2.mmproj-q8_0.gguf",
    "config.json"
]

api = HfApi()

print(f"🚀 Starting transfer from {SOURCE_REPO} to {TARGET_REPO}...")

for file_name in FILES_TO_TRANSFER:
    try:
        print(f"📦 Transferring: {file_name}...", end=" ", flush=True)
        local_path = hf_hub_download(repo_id=SOURCE_REPO, filename=file_name, token=TOKEN)
        api.upload_file(
            path_or_fileobj=local_path,
            path_in_repo=file_name,
            repo_id=TARGET_REPO,
            token=TOKEN
        )
        print("✅ Success!")
    except Exception as e:
        print(f"❌ Failed: {str(e)}")

print("\n✨ All files have been backed up to your repository!")
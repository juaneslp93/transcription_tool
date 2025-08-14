import os
import subprocess
import math
from .database import SessionLocal
from .models import Transcription, StatusEnum

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
CHUNK_SECONDS = int(os.environ.get("CHUNK_SECONDS", "300"))  # default 5 minutes
WHISPER_CPP_BIN = os.environ.get("WHISPER_CPP_BIN", "/usr/local/bin/whisper.cpp")  # set in env
WHISPER_MODEL = os.environ.get("WHISPER_MODEL", "/models/ggml-model.bin")  # set in env

def split_audio_to_chunks(filepath: str):
    # get duration
    import json
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", filepath]
    out = subprocess.check_output(cmd)
    duration = float(json.loads(out)["format"]["duration"])
    base = os.path.splitext(os.path.basename(filepath))[0]
    tmpdir = os.path.join(UPLOAD_DIR, f"{base}_chunks")
    os.makedirs(tmpdir, exist_ok=True)
    # convert to wav 16k mono first (ensures compatibility)
    conv = os.path.join(tmpdir, f"{base}_conv.wav")
    subprocess.check_call(["ffmpeg", "-y", "-i", filepath, "-ar", "16000", "-ac", "1", conv])
    # split into segments
    cmd = ["ffmpeg", "-y", "-i", conv, "-f", "segment", "-segment_time", str(CHUNK_SECONDS), "-c", "copy", os.path.join(tmpdir, "seg%04d.wav")]
    subprocess.check_call(cmd)
    files = sorted([os.path.join(tmpdir, f) for f in os.listdir(tmpdir) if f.startswith("seg") and f.endswith(".wav")])
    return files, int(math.ceil(duration))

def transcribe_with_whisper_cpp(audio_path: str):
    # This function calls whisper.cpp or another CLI binary.
    # The exact CLI flags depend on your local build; adjust WHISPER_CPP_BIN and WHISPER_MODEL env vars.
    if not os.path.exists(WHISPER_CPP_BIN):
        raise FileNotFoundError(f"Whisper binary not found at {WHISPER_CPP_BIN}. Set WHISPER_CPP_BIN env var.")
    cmd = [WHISPER_CPP_BIN, "-m", WHISPER_MODEL, "-f", audio_path]
    # Add language arg if you want, e.g., ["--language", "es"]
    out = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
    return out.decode("utf-8", errors="ignore")

def process_transcription(record_id: int, filepath: str):
    db = SessionLocal()
    rec = db.query(Transcription).get(record_id)
    try:
        rec.status = StatusEnum.processing
        db.commit()

        chunk_files, duration = split_audio_to_chunks(filepath)
        rec.duration = duration
        db.commit()

        full_text_parts = []
        for cf in chunk_files:
            try:
                txt = transcribe_with_whisper_cpp(cf)
            except Exception as e:
                txt = f"[error transcribing chunk {cf}: {e}]"
            full_text_parts.append(txt.strip())
            # Update partial text for progress visibility
            rec.text = "\n\n".join(full_text_parts)
            db.commit()

        rec.text = "\n\n".join(full_text_parts)
        rec.status = StatusEnum.done
        db.commit()
    except Exception as e:
        rec.status = StatusEnum.failed
        db.commit()
        print("Processing failed:", e)
    finally:
        db.close()

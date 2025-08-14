import os
import uuid
import aiofiles
from fastapi import FastAPI, File, UploadFile, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from .database import SessionLocal, engine, Base
from . import models
from .models import Transcription, StatusEnum
from .process_transcription import process_transcription

Base.metadata.create_all(bind=engine)

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="Transcription Service (local whisper.cpp)")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/upload")
async def upload_audio(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    uid = str(uuid.uuid4())
    filename = f"{uid}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    async with aiofiles.open(filepath, 'wb') as out_file:
        while content := await file.read(1024*1024):
            await out_file.write(content)

    db = next(get_db())
    record = Transcription(filename=filename, status=StatusEnum.pending)
    db.add(record)
    db.commit()
    db.refresh(record)

    background_tasks.add_task(process_transcription, record.id, filepath)
    return {"id": record.id, "filename": filename}

@app.get("/status/{id}")
def status(id: int):
    db = next(get_db())
    rec = db.query(Transcription).get(id)
    if not rec:
        raise HTTPException(status_code=404, detail="Not found")
    preview = (rec.text[:400] + "...") if rec.text else ""
    return {"id": rec.id, "status": rec.status.value, "text_preview": preview, "duration": rec.duration}

@app.get("/transcriptions")
def list_all():
    db = next(get_db())
    items = db.query(Transcription).order_by(Transcription.created_at.desc()).all()
    return [{"id": i.id, "filename": i.filename, "status": i.status.value, "created_at": i.created_at} for i in items]

@app.get("/download/{id}")
def download(id: int):
    db = next(get_db())
    rec = db.query(Transcription).get(id)
    if not rec:
        raise HTTPException(status_code=404, detail="Not found")
    filepath = os.path.join(UPLOAD_DIR, rec.filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="file not found")
    return FileResponse(filepath, filename=rec.filename)

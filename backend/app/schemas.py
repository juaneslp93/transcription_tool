from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TranscriptionCreate(BaseModel):
    filename: str

class TranscriptionOut(BaseModel):
    id: int
    filename: str
    status: str
    created_at: Optional[datetime]

    class Config:
        orm_mode = True

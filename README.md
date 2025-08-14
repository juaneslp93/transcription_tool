# Transcription Tool (FastAPI + whisper.cpp + React)

## What is included
- `backend/` : FastAPI app (uses SQLite by default). Accepts audio uploads, processes transcription by calling a local `whisper.cpp` CLI, stores results in SQLite.
- `frontend/` : Simple React (Vite) UI to upload audio and view history.
- `docker-compose.yml` : Builds both services. **Note**: whisper.cpp binary and model are NOT included and must be provided.

## Quickstart (local, without Docker)
1. Backend:
   - Install Python 3.10+
   - `cd backend`
   - `pip install -r requirements.txt`
   - Set environment vars:
     - `export WHISPER_CPP_BIN=/path/to/your/whisper.cpp/binary`
     - `export WHISPER_MODEL=/path/to/ggml-model.bin`
   - Run: `./run.sh`
   - API available at `http://localhost:8000`

2. Frontend:
   - Install Node 18+
   - `cd frontend`
   - `npm install`
   - `npm run dev`
   - Open `http://localhost:5173` (Vite default) or use the proxy to backend.

## Using Docker (recommended for easy setup)
1. Ensure you have Docker and docker-compose installed.
2. Place your `whisper.cpp` binary at the path referenced by `WHISPER_CPP_BIN` or adjust `docker-compose.yml` env.
3. Place the `ggml` model file accessible inside the container (e.g., mount to `/models/ggml-model.bin`).
4. Run:
   ```
   docker-compose up --build
   ```
5. Frontend: http://localhost:3000
   Backend: http://localhost:8000

## Notes & Next steps
- The repository **does not** include whisper.cpp or the GGML model (large files and licensing). Download and build whisper.cpp from https://github.com/ggerganov/whisper.cpp and place the binary and model as described.
- For large audio files, processing may take significant CPU time. Consider using a more powerful CPU or GPU-enabled solution.
- You can switch SQLite to PostgreSQL by updating `app/database.py` DATABASE_URL.


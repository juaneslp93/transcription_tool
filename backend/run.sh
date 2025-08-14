#!/bin/bash
# Run locally:
# export WHISPER_CPP_BIN=/path/to/whisper.cpp/main
# export WHISPER_MODEL=/path/to/ggml-model.bin
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

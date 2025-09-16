#!/bin/bash
set -e

export ENABLED_MODULES="streaming_whisper"
export MODULES="streaming_whisper"
export BYPASS_AUTHORIZATION="true"
export PYTHONPATH="/app"

# Force GPU usage
export WHISPER_DEVICE="cuda"
export WHISPER_MODEL_NAME="large-v3-turbo"
export CUDA_VISIBLE_DEVICES="0"

# Point to your local Faster-Whisper cache
export WHISPER_MODEL_PATH="/models/streaming-whisper/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo"

echo "Starting Skynet with streaming_whisper only..."
echo "WHISPER_MODEL_PATH: $WHISPER_MODEL_PATH"
echo "WHISPER_DEVICE: $WHISPER_DEVICE"

cd /app
source .venv/bin/activate
exec python3.11 -m skynet.main


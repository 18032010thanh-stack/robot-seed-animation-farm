set -euo pipefail
python3 -m venv "$RUNNER_TEMP/narrator"
source "$RUNNER_TEMP/narrator/bin/activate"
python -m pip install --quiet 'kokoro-onnx==0.4.9' soundfile
for file in kokoro-v1.0.onnx voices-v1.0.bin; do
  curl -fsSL --retry 2 --max-time 150 "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/$file" -o "$file"
done
sha256sum --check RENDER/voice-models.sha256
sha256sum kokoro-v1.0.onnx voices-v1.0.bin > result/voice-models.sha256
python STORY_SYSTEM/voice.py result/voice STORY_SYSTEM/story.json

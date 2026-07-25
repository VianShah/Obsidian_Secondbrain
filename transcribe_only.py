import sys
import json
import warnings
warnings.filterwarnings("ignore")

VALID_MODELS = ["base", "medium", "distil-large-v3"]

if len(sys.argv) < 2:
    print(json.dumps({"success": False, "error": "Missing audio file path."}))
    sys.exit(1)

model_size = sys.argv[2] if len(sys.argv) > 2 else "distil-large-v3"

if model_size not in VALID_MODELS:
    print(json.dumps({"success": False, "error": f"Invalid model '{model_size}'. Allowed models are: {', '.join(VALID_MODELS)}"}))
    sys.exit(1)

try:
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(sys.argv[1], beam_size=5)
    text = " ".join([segment.text for segment in segments])
    print(json.dumps({"success": True, "text": text}))
except ImportError:
    try:
        import whisper
        model = whisper.load_model(model_size)
        result = model.transcribe(sys.argv[1])
        print(json.dumps({"success": True, "text": result["text"]}))
    except Exception as e:
        print(json.dumps({"success": False, "error": str(e)}))
except Exception as e:
    print(json.dumps({"success": False, "error": str(e)}))

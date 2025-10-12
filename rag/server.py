from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI  # ✅ new client, no need for `import openai`

import os
import json
from pydub import AudioSegment
from pyannote.audio import Pipeline

from rag.ingest import ingest_text
from rag.query import answer
from rag.role_utils import assign_roles_llm




AUDIO_DIR = "data/audio"
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  # ✅ set key here
app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Q(BaseModel):
    question: str

def transcribe_audio(audio_path: str):
    """Transcribe audio + diarize with pyannote + align speakers."""
    hf_token = os.getenv("HF_TOKEN")

    if not client.api_key:
        raise ValueError("Missing OPENAI_API_KEY")
    if not hf_token:
        raise ValueError("Missing HF_TOKEN for HuggingFace diarization")

    # Convert to wav (mono, 16kHz) so pyannote works reliably
    audio = AudioSegment.from_file(audio_path)
    wav_path = audio_path.rsplit(".", 1)[0] + "_16k.wav"
    audio.export(wav_path, format="wav", parameters=["-ar", "16000", "-ac", "1"])

    # --- OpenAI Whisper transcription with timestamps ---
    with open(audio_path, "rb") as f:
        whisper_resp = client.audio.transcriptions.create(
            model="whisper-1",                 # ✅ use whisper model
            file=f,
            response_format="verbose_json"     # ✅ gives segments
        )

    # Convert to plain dict (Pydantic object → dict)
    whisper_dict = whisper_resp.model_dump()
    whisper_segments = whisper_dict.get("segments", [])

    # --- Pyannote diarization (speaker attribution) ---
    
    # Load pyannote diarization once (not every call)
    if not hasattr(transcribe_audio, "pipeline"):
        transcribe_audio.pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization",
            use_auth_token=hf_token
    )

    pipeline = transcribe_audio.pipeline

    # Run diarization
    diarization = pipeline({"audio": wav_path})


    # --- Align Whisper segments to speaker turns ---
    transcript = []
    for seg in whisper_segments:
        seg_start, seg_end, seg_text = seg["start"], seg["end"], seg["text"]

        # Find which speaker interval this segment falls into
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            if turn.start <= seg_start and seg_end <= turn.end:
                transcript.append({
                    "speaker": speaker,
                    "start": seg_start,
                    "end": seg_end,
                    "text": seg_text.strip()
                })
                break

    return transcript


@app.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    case_id: str = Form(...),
    client_name: str = Form(...),
    role: str = Form(...)
):
    # Save audio
    case_audio_dir = os.path.join(AUDIO_DIR, case_id)
    os.makedirs(case_audio_dir, exist_ok=True)

    audio_path = os.path.join(case_audio_dir, file.filename)
    with open(audio_path, "wb") as f:
        f.write(await file.read())

    # Process audio
    transcript = transcribe_audio(audio_path)

    # Assign roles (Officer/Suspect) with GPT
    transcript = assign_roles_llm(transcript)

    # Save transcript JSON to case folder
    with open(os.path.join(case_audio_dir, "transcript.json"), "w") as f:
        json.dump(transcript, f, indent=2)

    # Build one full text block for vector DB
    full_text = "\n".join(
        [f"{t['role']} ({t['speaker']}): {t['text']}" for t in transcript]
    )

    # Ingest into Chroma
    ingest_text(full_text, metadata={
        "case_id": case_id,
        "client_name": client_name,
        "role": role,
        "audio_file": audio_path
    })

    return {
        "case_id": case_id,
        "client_name": client_name,
        "role": role,
        "audio_saved": audio_path,
        "full_text": full_text,
        "transcript": transcript
    }


@app.post("/chat")
def chat(q: Q):
    return {"answer": answer(q.question)}

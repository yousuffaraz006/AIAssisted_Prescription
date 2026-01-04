from django.conf import settings
from dotenv import load_dotenv
import openai, json
import os

load_dotenv()

openai.api_key = os.environ.get("OPENAI_API_KEY")

def transcribe_audio(path):
    audio_file = open(path,"rb")
    transcript = openai.audio.transcriptions.create(
        file=audio_file,
        model="whisper-1"
    )
    return transcript.text

# LOAD YOUR FULL SCHEMA HERE AS A RAW STRING (no interpolation issues)
PRESCRIPTION_SCHEMA = """
{
  "patient": {
    "name": "string|null",
    "age": "integer|null",
    "gender": "string|null"
  },
  "symptoms": "string|null",
  "diagnosis": "string|null",
  "medications": [
    {
      "name": "string",
      "dosage": "string|null",
      "frequency": "string|null",
      "duration": "string|null",
      "instructions": "string|null"
    }
  ],
  "advice": "string|null",
  "follow_up": "string|null"
}
"""

def generate_prescription_from_transcript(transcript):

    prompt = f"""
You are a medical documentation assistant.
Convert the transcript into structured prescription JSON.

Schema to follow strictly:
{PRESCRIPTION_SCHEMA}

Rules:
- Return ONLY JSON, no notes or explanation.
- If a field is not mentioned, fill as null.
- Ensure JSON is valid & parseable.

Transcript:
\"\"\"{transcript}\"\"\"
"""

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0
    )

    result = response.choices[0].message.content.strip()
    return json.loads(result)
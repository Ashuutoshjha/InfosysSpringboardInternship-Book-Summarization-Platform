# tts_utils.py
import os
import tempfile
from gtts import gTTS
from pydub import AudioSegment

# Ensure ffmpeg is discoverable (keep this)
os.environ["PATH"] += os.pathsep + r"C:\Users\91914\Downloads\ffmpeg-master-latest-win64-gpl-shared\bin"

def text_to_speech(text: str) -> str:
    if not text or not text.strip():
        return None

    temp_dir = tempfile.gettempdir()
    mp3_path = os.path.join(temp_dir, "tts_summary.mp3")

    tts = gTTS(text=text, lang="en")
    tts.save(mp3_path)

    return mp3_path

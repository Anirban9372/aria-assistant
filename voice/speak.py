import edge_tts
import subprocess
import tempfile
import os
from config import TTS_VOICE


async def speak(text: str):
    output_path = tempfile.mktemp(suffix=".mp3")
    communicate = edge_tts.Communicate(text, TTS_VOICE)
    await communicate.save(output_path)
    subprocess.run(["mpg123", "-q", output_path])
    os.remove(output_path)

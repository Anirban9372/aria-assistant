import sounddevice as sd
import numpy as np
import wave
import io

SAMPLE_RATE = 16000
CHUNK_DURATION = 0.1
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_DURATION)
# calibrated from your ambient readings (~800-900)
SILENCE_THRESHOLD = 700
SILENCE_DURATION = 1.2           # seconds of quiet before we stop recording
MAX_DURATION = 12                # hard cap so it never hangs forever


def record_until_silence() -> bytes:
    """Records mic audio after the clap trigger. Returns WAV bytes."""
    silence_chunks_needed = int(SILENCE_DURATION / CHUNK_DURATION)
    max_chunks = int(MAX_DURATION / CHUNK_DURATION)

    frames = []
    silence_count = 0

    print("Listening for your command...")
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='int16',
                        blocksize=CHUNK_SAMPLES) as stream:
        for _ in range(max_chunks):
            chunk, _ = stream.read(CHUNK_SAMPLES)
            frames.append(chunk.copy())

            rms = np.sqrt(np.mean(chunk.astype(np.float32) ** 2))
            if rms < SILENCE_THRESHOLD:
                silence_count += 1
                if silence_count >= silence_chunks_needed and len(frames) > 8:
                    break
            else:
                silence_count = 0

    print("Done recording.")
    audio_data = np.concatenate(frames, axis=0)

    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_data.tobytes())

        audio_data = np.concatenate(frames, axis=0)

    # skip near-silent recordings entirely — no point sending to Gemini
    peak_level = np.abs(audio_data).max()
    if peak_level < 400:
        return None

    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_data.tobytes())

    return buf.getvalue()

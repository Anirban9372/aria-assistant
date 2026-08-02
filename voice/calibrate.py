import sounddevice as sd
import numpy as np
import time
from collections import deque

SAMPLE_RATE = 16000
CHUNK_SAMPLES = int(SAMPLE_RATE * 50 / 1000)
ROLLING_WINDOW = 15
WARMUP_CHUNKS = 6       # discard first ~300ms — skip stream-startup artifact
RATIO_THRESHOLD = 2.0
MIN_PEAK = 300


def run_combined_test():
    rolling = deque(maxlen=ROLLING_WINDOW)
    events = []
    phase = "SILENCE"

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='int16',
                        blocksize=CHUNK_SAMPLES) as stream:
        for _ in range(WARMUP_CHUNKS):
            stream.read(CHUNK_SAMPLES)

        start = time.time()
        print("\nPhase 1 — SILENCE for 5 seconds. Don't move, don't talk...")

        while True:
            elapsed = time.time() - start
            if elapsed < 5:
                phase = "SILENCE"
            elif elapsed < 5.3:
                if phase != "TRANSITION":
                    print("\nPhase 2 — CLAP 3 times now, spaced out...")
                phase = "TRANSITION"
            elif elapsed < 11:
                phase = "CLAPPING"
            else:
                break

            chunk, _ = stream.read(CHUNK_SAMPLES)
            peak = int(np.abs(chunk).max())

            if len(rolling) >= 5:
                avg = sum(rolling) / len(rolling)
                ratio = peak / max(avg, 1)
                if ratio > RATIO_THRESHOLD and peak > MIN_PEAK:
                    events.append((round(elapsed, 2), phase, peak,
                                  round(avg), round(ratio, 1)))

            rolling.append(peak)

    print("\n─────────────────────────────")
    for t, ph, peak, avg, ratio in events:
        print(f"  t={t}s  [{ph}]  peak={peak}  avg={avg}  ratio={ratio}x")

    silence_fp = [e for e in events if e[1] == "SILENCE"]
    claps = [e for e in events if e[1] == "CLAPPING"]

    print("─────────────────────────────")
    print(f"False positives during silence: {len(silence_fp)}")
    print(f"Detections during clapping:      {len(claps)}")


run_combined_test()

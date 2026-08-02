import sounddevice as sd
import numpy as np
import time
from collections import deque

SAMPLE_RATE = 16000
CHUNK_SAMPLES = int(SAMPLE_RATE * 50 / 1000)   # 50ms chunks
ROLLING_WINDOW = 15
WARMUP_CHUNKS = 6            # skip stream-startup artifact
RATIO_THRESHOLD = 2.0
MIN_PEAK = 300
DOUBLE_CLAP_WINDOW = 1.0     # seconds allowed between clap 1 and clap 2
REFRACTORY_MS = 200          # ignore spikes this soon after a detected clap


class ClapListener:
    def __init__(self):
        self.rolling = deque(maxlen=ROLLING_WINDOW)

    def listen_for_trigger(self):
        """Blocks until a double-clap is detected. Returns True."""
        print("Listening for double-clap...")
        last_clap_time = 0
        first_clap_time = None

        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='int16',
                            blocksize=CHUNK_SAMPLES) as stream:
            for _ in range(WARMUP_CHUNKS):
                stream.read(CHUNK_SAMPLES)

            while True:
                chunk, _ = stream.read(CHUNK_SAMPLES)
                peak = int(np.abs(chunk).max())
                now = time.time()

                if len(self.rolling) >= 5:
                    avg = sum(self.rolling) / len(self.rolling)
                    ratio = peak / max(avg, 1)

                    if (ratio > RATIO_THRESHOLD and peak > MIN_PEAK
                            and (now - last_clap_time) * 1000 > REFRACTORY_MS):
                        last_clap_time = now

                        if first_clap_time is None:
                            first_clap_time = now
                            print("Clap 1 detected — clap again to activate")
                        elif now - first_clap_time <= DOUBLE_CLAP_WINDOW:
                            print("Double-clap confirmed!")
                            return True
                        else:
                            first_clap_time = now
                            print("Clap 1 detected — clap again to activate")

                self.rolling.append(peak)

                if first_clap_time and (now - first_clap_time) > DOUBLE_CLAP_WINDOW:
                    first_clap_time = None

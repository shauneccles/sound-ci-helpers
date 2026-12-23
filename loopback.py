import threading

import numpy as np
import soundcard as sc

rate = 48000
tone = 0.5 * np.sin(2 * np.pi * 1000 * np.arange(4 * rate) / rate)
speaker = sc.default_speaker()
loopback = sc.get_microphone(speaker.id, include_loopback=True)
player = threading.Thread(target=speaker.play, args=(tone, rate))
player.start()
with loopback.recorder(rate) as recorder:
    sound = recorder.record(2 * rate)[:, 0]
player.join()
level = np.sqrt(np.mean(sound**2))
peak = np.argmax(np.abs(np.fft.rfft(sound))) * rate / len(sound)
print(f"LEVEL {level:.3f}, loudest at {peak:.0f} Hz", flush=True)

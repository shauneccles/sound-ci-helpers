import subprocess
import sys

import numpy as np
import sounddevice as sd

if len(sys.argv) > 1:
    index = int(sys.argv[1])
    out = sd.query_devices(kind="output")
    out_rate = int(out["default_samplerate"])
    position = 0

    def play(data, frames, time, status):
        global position
        data[:] = 0.5 * np.sin(2 * np.pi * 1000 * (position + np.arange(frames)) / out_rate)[:, None]
        position += frames

    device = sd.query_devices(index)
    rate = int(device["default_samplerate"])
    channels = min(2, device["max_input_channels"])
    with sd.OutputStream(samplerate=out_rate, channels=2, callback=play):
        sound = sd.rec(2 * rate, samplerate=rate, channels=channels, device=index, blocking=True)
    sound = sound[rate:, 0]
    level = np.sqrt(np.mean(sound**2))
    peak = np.argmax(np.abs(np.fft.rfft(sound))) * rate / len(sound)
    print(f"level {level:.3f}, loudest at {peak:.0f} Hz")
    raise SystemExit

print("REC default", sd.default.device, "| output:", sd.query_devices(kind="output")["name"])
for device in sd.query_devices():
    if not device["max_input_channels"]:
        continue
    api = sd.query_hostapis(device["hostapi"])["name"]
    try:
        run = subprocess.run([sys.executable, __file__, str(device["index"])], capture_output=True, text=True, timeout=20)
        result = run.stdout.strip() or (run.stderr.strip().splitlines() or [f"exit {run.returncode}"])[-1]
    except subprocess.TimeoutExpired:
        result = "timeout"
    print(f"REC {device['index']} {api} | {device['name'].splitlines()[0]} | {result}", flush=True)

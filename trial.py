import os
import subprocess
import sys
import threading
import time
import traceback
import wave

LOG = open(sys.argv[1], "a", buffering=1)
START = time.monotonic()


def say(*words):
    print(f"{time.monotonic() - START:6.2f}", *words, file=LOG, flush=True)


def main():
    import numpy as np

    from mac_loopback import add_loopback

    say("uid", os.getuid(), "euid", os.geteuid())
    add_loopback("Trial [Loopback]")
    say("added the loopback")
    import sounddevice as sd

    say([d["name"] for d in sd.query_devices()])
    rate = 48000
    tone = 0.5 * np.sin(2 * np.pi * 1000 * np.arange(60 * rate) / rate)
    path = sys.argv[1] + ".wav"
    with wave.open(path, "wb") as file:
        file.setparams((1, 2, rate, 0, "NONE", ""))
        file.writeframes((tone * 32767).astype("<i2").tobytes())

    def hear(what, seconds):
        [device] = [d["index"] for d in sd.query_devices() if d["name"] == "Trial [Loopback]"]
        blocks, statuses = [], []

        def callback(data, frames, when, status):
            blocks.append(data.copy())
            if status:
                statuses.append(str(status))

        say(what, "opening")
        with sd.InputStream(device=device, samplerate=rate, channels=2, callback=callback):
            say(what, "opened")
            time.sleep(seconds)
        sound = np.concatenate(blocks)[:, 0] if blocks else np.zeros(0)
        seconds_heard = [sound[i : i + rate] for i in range(rate, len(sound) - rate, rate)]
        levels = [float(np.sqrt(np.mean(s**2))) for s in seconds_heard]
        peaks = {int(np.argmax(np.abs(np.fft.rfft(s)))) for s in seconds_heard}
        say(what, f"heard {len(sound) / rate:.2f} s of {seconds}, level {min(levels, default=0):.3f} to {max(levels, default=0):.3f}, peaks {sorted(peaks)} Hz, {len(statuses)} overflows")

    hear("nothing playing", 5)
    player = subprocess.Popen(["afplay", path])
    time.sleep(1)
    hear("tone", 40)
    sd._terminate()
    sd._initialize()
    hear("tone, PortAudio restarted", 6)
    player.kill()
    say("done")


threading.Timer(150, lambda: (say("gave up"), os._exit(1))).start()
try:
    main()
except BaseException:
    say(traceback.format_exc())
os._exit(0)

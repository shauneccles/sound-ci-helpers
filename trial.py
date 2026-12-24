import os
import subprocess
import sys
import threading
import time
import traceback
import wave

LOG = open(sys.argv[1], "a", buffering=1)
VARIANT = sys.argv[2].split("+")
START = time.monotonic()


def say(*words):
    print(f"{time.monotonic() - START:6.2f}", *words, file=LOG, flush=True)


def main():
    import numpy as np

    from audio_hotplug import add_loopback, create_monitor

    say("uid", os.getuid(), "euid", os.geteuid())
    say("added the loopback:", add_loopback("Trial [Loopback]"))
    changes = []
    monitor = create_monitor(debounce_ms=50)
    if "monitor" in VARIANT:
        monitor.start(lambda: changes.append(1))
    import sounddevice as sd

    say([d["name"] for d in sd.query_devices()])
    rate = 48000
    seconds = np.arange(60 * rate) / rate
    tone = 0.5 * np.sin(2 * np.pi * np.outer(seconds, [1000, 500]))  # left, right
    path = sys.argv[1] + ".wav"
    with wave.open(path, "wb") as file:
        file.setparams((2, 2, rate, 0, "NONE", ""))
        file.writeframes((tone * 32767).astype("<i2").tobytes())

    def hear(what, seconds, name="Trial [Loopback]"):
        [device] = [d["index"] for d in sd.query_devices() if d["name"] == name]
        blocks, statuses = [], []

        def callback(data, frames, when, status):
            blocks.append(data.copy())
            if status:
                statuses.append(str(status))

        say(what, "opening")
        with sd.InputStream(device=device, samplerate=rate, channels=1, dtype=np.float32, latency="low", blocksize=rate // 60, callback=callback):
            say(what, "opened")
            time.sleep(seconds)
        sound = np.concatenate(blocks)[:, 0] if blocks else np.zeros(0)
        seconds_heard = [sound[i : i + rate] for i in range(rate, len(sound) - rate, rate)]
        levels = [float(np.sqrt(np.mean(s**2))) for s in seconds_heard]
        peaks = {int(p) for s in seconds_heard for p in np.argsort(np.abs(np.fft.rfft(s)))[-2:]}
        say(what, f"heard {len(sound) / rate:.2f} s of {seconds}, level {min(levels, default=0):.3f} to {max(levels, default=0):.3f}, peaks {sorted(peaks)} Hz, {len(statuses)} overflows")
        return min(levels, default=0)

    def play():
        return subprocess.Popen(["afplay", path])

    player = play()
    time.sleep(1)
    for i in range(1, 7):
        heard = hear(f"RESULT {VARIANT[0]} {i}, player {player.poll()}", 5)
        if heard < 0.1:
            say("SILENT: a second player")
            second = play()
            time.sleep(1)
            heard = hear("SILENT, with a second player", 3)
            second.kill()
            if heard < 0.1:
                sd._terminate()
                say("SILENT: a new loopback", add_loopback("Second [Loopback]"))
                sd._initialize()
                hear("SILENT, through a new loopback", 3, "Second [Loopback]")
                second = play()
                time.sleep(1)
                hear("SILENT, new loopback and player", 3, "Second [Loopback]")
                second.kill()
            break
    player.kill()
    monitor.stop()
    say("device changes seen:", len(changes))
    say("done")


threading.Timer(90, lambda: (say("gave up"), os._exit(1))).start()
try:
    main()
except BaseException:
    say(traceback.format_exc())
os._exit(0)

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


def add(name):
    import CoreAudio as ca
    from Foundation import NSDate, NSRunLoop

    from audio_hotplug._platform.macos_loopback import _devices

    alloc = ca.CATapDescription.alloc()
    if "stereo" in VARIANT:
        tap_of = alloc.initStereoGlobalTapButExcludeProcesses_([])
    else:
        tap_of = alloc.initMonoGlobalTapButExcludeProcesses_([])
    tap_of.setPrivate_(True)
    uid = tap_of.UUID().UUIDString()
    status, tap = ca.AudioHardwareCreateProcessTap(tap_of, None)
    sub = {"uid": uid}
    if "drift" in VARIANT:
        sub["drift"] = True
    settings = {"name": name, "uid": uid if "sameuid" in VARIANT else "loopback-" + uid, "private": True, "taps": [sub]}
    if "autostart" in VARIANT:
        settings["tapautostart"] = True
    status2, device = ca.AudioHardwareCreateAggregateDevice(settings, None)
    say("tap", status, tap, "device", status2, device)
    while device not in _devices():
        if "runloop" in VARIANT:
            NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.02))
        else:
            time.sleep(0.01)


def main():
    import numpy as np

    add("Trial [Loopback]")
    import sounddevice as sd

    rate = 48000
    seconds = np.arange(20 * rate) / rate
    tone = 0.5 * np.sin(2 * np.pi * np.outer(seconds, [1000, 500]))  # left, right
    path = sys.argv[1] + ".wav"
    with wave.open(path, "wb") as file:
        file.setparams((2, 2, rate, 0, "NONE", ""))
        file.writeframes((tone * 32767).astype("<i2").tobytes())
    player = subprocess.Popen(["afplay", path])
    time.sleep(1)
    [device] = [d for d in sd.query_devices() if d["name"] == "Trial [Loopback]"]
    blocks = []
    with sd.InputStream(device=device["index"], samplerate=rate, channels=1, dtype=np.float32, latency="low", blocksize=rate // 60, callback=lambda data, *_: blocks.append(data.copy())):
        time.sleep(4)
    player.kill()
    sound = np.concatenate(blocks)[rate:, 0]
    peaks = sorted(int(p * rate / len(sound)) for p in np.argsort(np.abs(np.fft.rfft(sound)))[-2:])
    say("RESULT", "+".join(VARIANT), f"{device['max_input_channels']} in, {device['default_samplerate']:.0f} Hz, level {np.sqrt(np.mean(sound**2)):.3f}, peaks {peaks}")
    say("done")


threading.Timer(40, lambda: (say("gave up"), os._exit(1))).start()
try:
    main()
except BaseException:
    say(traceback.format_exc())
os._exit(0)

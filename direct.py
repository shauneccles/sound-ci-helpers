"""The same without PortAudio: catap reads the tap itself."""
import os
import subprocess
import sys
import threading
import time
import traceback

LOG = open(sys.argv[1], "a", buffering=1)
START = time.monotonic()


def say(*words):
    print(f"{time.monotonic() - START:6.2f}", *words, file=LOG, flush=True)


threading.Timer(75, lambda: (say("gave up"), os._exit(1))).start()
try:
    from catap import record_system_audio

    session = record_system_audio(sys.argv[1] + ".wav")
    player = subprocess.Popen(["afplay", "/System/Library/Sounds/Submarine.aiff"])
    say("starting")
    session.start()
    say("started")
    subprocess.run(["afplay", "/System/Library/Sounds/Submarine.aiff"])
    session.stop()
    say(f"heard {session.duration_seconds:.2f} s, only silence: {session.captured_only_silence}")
    say("done")
except BaseException:
    say(traceback.format_exc())
os._exit(0)

"""The same with catap, which reads the tap without PortAudio."""
import faulthandler
import subprocess

from catap import record_system_audio

faulthandler.dump_traceback_later(25)
player = subprocess.Popen(["afplay", "tone.wav"])
session = record_system_audio("catap.wav")
session.record_for(4)
player.wait()
print("RESULT catap", session.duration_seconds, "s, only silence:", session.captured_only_silence, flush=True)

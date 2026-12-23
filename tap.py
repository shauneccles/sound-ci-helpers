"""Record what the Mac plays: a process tap in a private aggregate device, opened with sounddevice."""
import ctypes
import subprocess
import wave

import numpy as np
import objc
import sounddevice as sd
from Foundation import NSArray, NSDictionary

core_audio = ctypes.CDLL("/System/Library/Frameworks/CoreAudio.framework/CoreAudio")


def check(status):
    if status:
        raise OSError(f"Core Audio: {status} {status.to_bytes(4, 'big', signed=True)!r}")


def devices(when):
    for device in sd.query_devices():
        print(f"DEV {when}: {device['index']} {device['name']} ({device['max_input_channels']} in, {device['max_output_channels']} out)")


devices("before")
description = objc.lookUpClass("CATapDescription").alloc().initStereoGlobalTapButExcludeProcesses_(NSArray.array())
description.setPrivate_(True)
tap = ctypes.c_uint32()
check(core_audio.AudioHardwareCreateProcessTap(ctypes.c_void_p(objc.pyobjc_id(description)), ctypes.byref(tap)))
print("TAP", tap.value)
settings = NSDictionary.dictionaryWithDictionary_({
    "name": "What the Mac plays",
    "uid": "sound-ci-helpers-tap",
    "private": True,
    "tapautostart": True,
    "taps": [{"uid": description.UUID().UUIDString(), "drift": True}],
})
aggregate = ctypes.c_uint32()
check(core_audio.AudioHardwareCreateAggregateDevice(ctypes.c_void_p(objc.pyobjc_id(settings)), ctypes.byref(aggregate)))
print("AGGREGATE", aggregate.value)
devices("after, same PortAudio")
sd._terminate()
sd._initialize()
devices("after, PortAudio started again")

rate = 48000
tone = 0.5 * np.sin(2 * np.pi * 1000 * np.arange(6 * rate) / rate)
with wave.open("tone.wav", "wb") as file:
    file.setparams((1, 2, rate, 0, "NONE", ""))
    file.writeframes((tone * 32767).astype("<i2").tobytes())
[device] = [d for d in sd.query_devices() if d["name"] == "What the Mac plays"]
player = subprocess.Popen(["afplay", "tone.wav"])
rate = int(device["default_samplerate"])
sound = sd.rec(3 * rate, samplerate=rate, channels=2, device=device["index"], blocking=True)[rate:, 0]
player.wait()
level = np.sqrt(np.mean(sound**2))
peak = np.argmax(np.abs(np.fft.rfft(sound))) * rate / len(sound)
print(f"RESULT at {rate} Hz: level {level:.3f}, loudest at {peak:.0f} Hz")
core_audio.AudioHardwareDestroyAggregateDevice(aggregate)
core_audio.AudioHardwareDestroyProcessTap(tap)

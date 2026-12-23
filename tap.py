"""Record what the Mac plays: a process tap in an aggregate device, opened with sounddevice."""
import ctypes
import faulthandler
import subprocess
import sys
import time
import wave

import numpy as np
import objc
import sounddevice as sd
from Foundation import NSArray, NSDate, NSDictionary, NSRunLoop

core_audio = ctypes.CDLL("/System/Library/Frameworks/CoreAudio.framework/CoreAudio")
name = f"What the Mac plays {time.time():.0f}"
print = __import__("functools").partial(print, flush=True)
private, with_output = "private" in sys.argv, "output" in sys.argv


class Address(ctypes.Structure):
    _fields_ = [("selector", ctypes.c_uint32), ("scope", ctypes.c_uint32), ("element", ctypes.c_uint32)]


def four(code):
    return int.from_bytes(code, "big")


def check(status):
    if status:
        raise OSError(f"Core Audio: {status} {status.to_bytes(4, 'big', signed=True)!r}")


def read(thing, selector, into):
    size = ctypes.c_uint32(ctypes.sizeof(into))
    address = Address(four(selector), four(b"glob"), 0)
    check(core_audio.AudioObjectGetPropertyData(thing, ctypes.byref(address), 0, None, ctypes.byref(size), ctypes.byref(into)))
    return size.value


def ids():
    found = (ctypes.c_uint32 * 64)()
    return list(found[: read(1, b"dev#", found) // 4])


print("VARIANT", sys.argv[1:], "Core Audio's devices:", ids())
description = objc.lookUpClass("CATapDescription").alloc().initStereoGlobalTapButExcludeProcesses_(NSArray.array())
description.setPrivate_(private)
tap = ctypes.c_uint32()
check(core_audio.AudioHardwareCreateProcessTap(ctypes.c_void_p(objc.pyobjc_id(description)), ctypes.byref(tap)))
settings = {
    "name": name,
    "uid": f"tap-{time.time()}",
    "private": private,
    "tapautostart": "autostart" in sys.argv,
    "taps": [{"uid": description.UUID().UUIDString(), "drift": True}],
}
if with_output:
    default = ctypes.c_uint32()
    read(1, b"dOut", default)
    uid = ctypes.c_void_p()
    read(default.value, b"uid ", uid)
    uid = str(objc.objc_object(c_void_p=uid.value))
    settings |= {"master": uid, "subdevices": [{"uid": uid}]}
settings = NSDictionary.dictionaryWithDictionary_(settings)
aggregate = ctypes.c_uint32()
check(core_audio.AudioHardwareCreateAggregateDevice(ctypes.c_void_p(objc.pyobjc_id(settings)), ctypes.byref(aggregate)))
print("TAP", tap.value, "AGGREGATE", aggregate.value)
start = time.monotonic()
while aggregate.value not in ids() and time.monotonic() - start < 5:
    NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.05))
print(f"Core Audio's devices after {time.monotonic() - start:.2f} s:", ids())
sd._terminate()
sd._initialize()
for device in sd.query_devices():
    print(f"DEV {device['index']} {device['name']} ({device['max_input_channels']} in, {device['max_output_channels']} out)")

try:
    [device] = [d for d in sd.query_devices() if d["name"] == name]
    rate = 48000
    tone = 0.5 * np.sin(2 * np.pi * 1000 * np.arange(6 * rate) / rate)
    with wave.open("tone.wav", "wb") as file:
        file.setparams((1, 2, rate, 0, "NONE", ""))
        file.writeframes((tone * 32767).astype("<i2").tobytes())
    player = subprocess.Popen(["afplay", "tone.wav"])
    faulthandler.dump_traceback_later(25)
    rate = int(device["default_samplerate"])
    channels = device["max_input_channels"]
    blocks = []
    with sd.InputStream(samplerate=rate, channels=channels, device=device["index"], callback=lambda data, *_: blocks.append(data.copy())) as stream:
        print("OPEN", stream.active)
        time.sleep(4)
    print("RESULT", sys.argv[1:], len(blocks), "blocks")
    sound = np.concatenate(blocks)[rate:]
    player.wait()
    for channel in range(channels):
        one = sound[:, channel]
        level = np.sqrt(np.mean(one**2))
        peak = np.argmax(np.abs(np.fft.rfft(one))) * rate / len(one)
        print(f"RESULT {sys.argv[1:]} channel {channel} at {rate} Hz: level {level:.3f}, loudest at {peak:.0f} Hz")
except Exception as error:
    print("RESULT", sys.argv[1:], type(error).__name__, error)
finally:
    core_audio.AudioHardwareDestroyAggregateDevice(aggregate)
    core_audio.AudioHardwareDestroyProcessTap(tap)

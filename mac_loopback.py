"""List what the Mac plays among the inputs: macOS 14.2 or newer, no driver, no root."""

import ctypes
import os

import objc
from Foundation import NSArray, NSDate, NSDictionary, NSRunLoop

_core_audio = ctypes.CDLL("/System/Library/Frameworks/CoreAudio.framework/CoreAudio")


class _Address(ctypes.Structure):
    _fields_ = [("selector", ctypes.c_uint32), ("scope", ctypes.c_uint32), ("element", ctypes.c_uint32)]


def _check(status: int) -> None:
    if status:
        raise OSError(f"Core Audio answered {status}")


def _device_ids() -> list[int]:
    ids = (ctypes.c_uint32 * 256)()
    size = ctypes.c_uint32(ctypes.sizeof(ids))
    address = _Address(int.from_bytes(b"dev#", "big"), int.from_bytes(b"glob", "big"), 0)
    _check(_core_audio.AudioObjectGetPropertyData(1, ctypes.byref(address), 0, None, ctypes.byref(size), ids))
    return list(ids[: size.value // 4])


def add_loopback(name: str) -> int:
    """Add an input that hears what the Mac plays, until this process ends.

    Before PortAudio starts, which looks for devices only then."""
    description = objc.lookUpClass("CATapDescription").alloc().initStereoGlobalTapButExcludeProcesses_(NSArray.array())
    description.setPrivate_(True)
    tap = ctypes.c_uint32()
    _check(_core_audio.AudioHardwareCreateProcessTap(ctypes.c_void_p(objc.pyobjc_id(description)), ctypes.byref(tap)))
    settings = NSDictionary.dictionaryWithDictionary_({
        "name": name,
        "uid": f"loopback-{os.getpid()}",
        "private": True,
        "taps": [{"uid": description.UUID().UUIDString(), "drift": True}],
    })
    device = ctypes.c_uint32()
    _check(_core_audio.AudioHardwareCreateAggregateDevice(ctypes.c_void_p(objc.pyobjc_id(settings)), ctypes.byref(device)))
    for _ in range(100):
        if device.value in _device_ids():
            break
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.02))
    return device.value

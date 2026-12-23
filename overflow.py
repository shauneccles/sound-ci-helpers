# From https://github.com/bastibe/SoundCard/issues/202, with the size that soundcard reserves
import struct

import soundcard as sc
import soundcard.mediafoundation as mf

print("OVERFLOW soundcard reserves", mf._ffi.sizeof("PROPVARIANT"), "bytes", flush=True)
spk = sc.default_speaker()
ps = mf._ffi.new("IPropertyStore **")
ptr = spk._device_ptr()
mf._com.check_error(ptr[0][0].lpVtbl.OpenPropertyStore(ptr[0], 0, ps))
mf._com.release(ptr)
buf = mf._ole32.CoTaskMemAlloc(32)
mf._ffi.memmove(buf, b"\xAB" * 32, 32)
key = mf._ffi.new("PROPERTYKEY *", [[0xF19F064D, 0x82C, 0x4E27, [0xBC, 0x73, 0x68, 0x82, 0xA1, 0xBB, 0x8E, 0x4C]], 0])
mf._com.check_error(ps[0][0].lpVtbl.GetValue(ps[0], key, mf._ffi.cast("PROPVARIANT *", buf)))
raw = bytes(mf._ffi.buffer(mf._ffi.cast("char *", buf), 32))
print("OVERFLOW type", struct.unpack("<H", raw[:2])[0], "| bytes 16-23", raw[16:24].hex(), "| bytes 24-31", raw[24:32].hex(), flush=True)

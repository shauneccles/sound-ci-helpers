import os
name = os.environ["APP"]
a = Analysis(["trial.py"], hiddenimports=["mac_loopback"])
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name=name, console=False)
plist = {"NSMicrophoneUsageDescription": "Trial of the microphone text"}
if name == "WithText":
    plist["NSAudioCaptureUsageDescription"] = "Trial of the system audio text"
app = BUNDLE(exe, a.binaries, a.datas, name=name + ".app", bundle_identifier="com.example." + name.lower(), info_plist=plist)

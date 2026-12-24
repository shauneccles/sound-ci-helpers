import os
from PyInstaller.utils.hooks import collect_all
name = os.environ["APP"]
script = "direct.py" if name == "Direct" else "trial.py"
datas, binaries, hidden = collect_all("catap") if name == "Direct" else ([], [], ["mac_loopback"])
a = Analysis([script], datas=datas, binaries=binaries, hiddenimports=hidden)
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name=name, console=False)
plist = {"NSMicrophoneUsageDescription": "Trial of the microphone text", "NSAudioCaptureUsageDescription": "Trial of the system audio text"}
app = BUNDLE(exe, a.binaries, a.datas, name=name + ".app", bundle_identifier="com.example." + name.lower(), info_plist=plist)

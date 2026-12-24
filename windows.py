"""Every window on the screen, which needs no permission to list."""
import Quartz

for w in Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionOnScreenOnly, 0):
    b = w["kCGWindowBounds"]
    if w.get("kCGWindowOwnerName") not in ("Dock", "Control Center", "Window Server", "SystemUIServer", "Finder", "Spotlight", "Notification Center"):
        print("PROMPT? window of", w.get("kCGWindowOwnerName"), [int(b[k]) for k in ("X", "Y", "Width", "Height")], "layer", w["kCGWindowLayer"])

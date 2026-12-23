"""Allow what may use the microphone to record the system's audio too."""
import glob
import os
import sqlite3
import sys

for path in ["/Library/Application Support/com.apple.TCC/TCC.db", *glob.glob("/Users/*/Library/Application Support/com.apple.TCC/TCC.db")]:
    try:
        db = sqlite3.connect(path)
        columns = [row[1] for row in db.execute("pragma table_info(access)")]
        print("TCC", path, db.execute("select service, client, auth_value from access where service in ('kTCCServiceMicrophone', 'kTCCServiceAudioCapture')").fetchall())
        if len(sys.argv) > 1:
            rest = ", ".join(c for c in columns if c != "service")
            db.execute(f"insert or replace into access (service, {rest}) select 'kTCCServiceAudioCapture', {rest} from access where service = 'kTCCServiceMicrophone'")
            db.commit()
            print("TCC granted", db.execute("select count(*) from access where service = 'kTCCServiceAudioCapture'").fetchall())
    except sqlite3.Error as error:
        print("TCC", path, error)

"""Optional RFID input (Raspberry Pi + RC522). Posts tags to the same basket API
as the camera.  Usage: python rfid_reader.py <SESSION_ID> [http://host:5000]"""
import sys, requests
from mfrc522 import SimpleMFRC522

sid = sys.argv[1]
base = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:5000"
reader = SimpleMFRC522()
while True:
    _, text = reader.read()                 # tag text must equal product tag, e.g. P001
    r = requests.post(f"{base}/api/basket/add", json={"session": sid, "tag": text.strip()})
    print(text.strip(), r.status_code)

Import("env")
import subprocess
import sys
import re

EXPECTED_MAC = "9c:cc:01:99:d8:90"  # MAC ESPRowingMonitor ESP32-C3 SuperMini

def check_mac(source, target, env):
    port = env.get("UPLOAD_PORT")
    if not port:
        try:
            port = env.GetProjectOption("upload_port")
        except Exception:
            print("check_mac: porta non definita, salto il controllo MAC")
            return

    esptool = env.subst("$PYTHONEXE")
    result = subprocess.run(
        [esptool, "-m", "esptool", "--port", port, "chip_id"],
        capture_output=True, text=True
    )

    output = result.stdout + result.stderr
    match = re.search(r"MAC:\s*([0-9a-f:]{17})", output, re.IGNORECASE)

    if not match:
        print(f"\n[check_mac] ERRORE: impossibile leggere il MAC da {port}")
        print(output)
        sys.exit(1)

    actual_mac = match.group(1).lower()
    expected = EXPECTED_MAC.lower()

    if actual_mac != expected:
        print(f"\n[check_mac] DISPOSITIVO SBAGLIATO!")
        print(f"  Porta:    {port}")
        print(f"  MAC letto:   {actual_mac}")
        print(f"  MAC atteso:  {expected}  (ESPRowingMonitor)")
        print(f"  → Controlla i cavi USB prima di procedere.")
        sys.exit(1)

    print(f"[check_mac] OK — MAC {actual_mac} corrisponde a ESPRowingMonitor")

env.AddPreAction("upload", check_mac)

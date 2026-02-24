import os
import re

def get_latest_spc_file(path):
    # Alle Dateien mit dem genauen Muster "brandenburg-spc<number>.png" finden
    pattern = re.compile(r"^brandenburg-spc(\d+)\.png$", re.IGNORECASE)  # Regex für "brandenburg-spc<number>.png"
    files = [f for f in os.listdir(path) if pattern.match(f)]
    if not files:
        raise FileNotFoundError("Keine Dateien mit dem Muster 'brandenburg-spc<number>.png' gefunden.")
    
    # Extrahiere die Nummern aus den Dateinamen und finde die größte Nummer
    sp_numbers = []
    for f in files:
        match = pattern.match(f)
        if match:
            sp_numbers.append(int(match.group(1)))  # Extrahiere die Zahl nach "spc"
    
    if not sp_numbers:
        raise ValueError("Keine gültigen spc-Nummern in den Dateinamen gefunden.")
    
    latest_sp = max(sp_numbers)  # Neueste spc-Nummer finden
    latest_file = f"brandenburg-spc{latest_sp}.png"  # Datei mit der neuesten Nummer
    return os.path.join(path, latest_file)

# Beispielaufruf
if __name__ == "__main__":
    path = os.getcwd()  # aktuelles Verzeichnis verwenden
    try:
        latest_file = get_latest_spc_file(path)
        print(f"Die neueste Datei ist: {latest_file}")
    except (FileNotFoundError, ValueError) as e:
        print(f"Fehler: {e}")
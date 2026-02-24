
from PIL import Image
from collections import Counter
import os, sys
import re
import numpy as np
from pathlib import Path


script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

from recentspc import get_latest_spc_file
import plotly.express as px
from colorama import Fore, Style, init
import argparse
from datetime import datetime, timedelta
init(autoreset=True)


parser = argparse.ArgumentParser(description="Analyse von Brandenburg SPC-Bildern")

default_spc = (script_dir / ".." / "SPC" / "Exports").resolve()
parser.add_argument("--spc-dir", type=str, default=str(default_spc),
                    help="Verzeichnis, in dem nach brandenburg-spc Dateien gesucht wird")
args = parser.parse_args()
spc_dir = Path(args.spc_dir).expanduser().resolve()
if not spc_dir.exists():
    print(f"SPC-Verzeichnis existiert nicht: {spc_dir}")
    sys.exit(1)




# Farben für Risiko-Level
risiko_farben_terminal = {
    "High Risk": Fore.MAGENTA,  # Pink
    "Moderate Risk": Fore.RED,  # Red
    "Enhanced Risk": Fore.LIGHTRED_EX,  # More yellowish
    "Slight Risk": Fore.YELLOW,  # Yellow
    "Marginal Risk": Fore.GREEN,  # Green
    "Kein Risiko / unbekannt": Fore.WHITE,  # Default for unknown risks
    "Koordinaten außerhalb des Bildes": Fore.WHITE  # Default for out-of-bounds
}

# Farbdefinitionen für Risikostufen (Area-Farben, hex → RGB)
RISK_AREAS = {
    "HOCH": (255, 128, 255),
    "MDT": (230, 128, 128),
    "EHT": (230, 194, 128),
    "GRNG": (247, 247, 128),
    "WZG": (128, 197, 128),
    "TSTM": (193, 233, 193)
}

# Toleranzwert für Farbvergleich
COLOR_TOLERANCE = 20

# Bild laden: verwende die aktuellste spc-Datei im Skript-Verzeichnis
try:
    latest_spc = Path(get_latest_spc_file(str(spc_dir)))
    img = Image.open(str(latest_spc)).convert('RGB')
    pixels = list(img.getdata())
    print(f"Verwende SPC-Bild: {latest_spc.name}")
except FileNotFoundError:
    print("Keine SPC-Dateien im Verzeichnis gefunden. Bitte legen Sie brandenburg-spc<N>.png Dateien in", spc_dir)
    sys.exit(1)
except Exception as e:
    print(f"Fehler beim Laden der aktuellen SPC-Datei: {e}")
    sys.exit(1)

# Top 10 Farben finden
counter = Counter(pixels)
most_common = counter.most_common(10)

print("\nTop 10 meistverwendete Farben im Bild (RGB und Hex):")
for i, (rgb, count) in enumerate(most_common, 1):
    hex_code = '#%02x%02x%02x' % rgb
    print(f"{i}. {rgb} -> {hex_code} (Pixel: {count})")

from PIL import Image
import numpy as np


outlook_image_path_1 = Path(get_latest_spc_file(str(spc_dir)))
# gegebenenfalls eine Maske separat laden
mask_image_path = script_dir / "brandebourg-mask.png"

outlook_img = Image.open(str(outlook_image_path_1)).convert("RGB")
mask_img = Image.open(str(mask_image_path)).convert("RGB")


if outlook_img.size != mask_img.size:
    mask_img = mask_img.resize(outlook_img.size, Image.NEAREST)


outlook_data = np.array(outlook_img)
mask_data = np.array(mask_img)


mask_reference = (0, 0, 255)  # Reines Blau
mask_tolerance = 60
mask_area = np.all(np.abs(mask_data - mask_reference) <= mask_tolerance, axis=-1)


risk_colors = {
    "HIGH": "FF80FF",
    "MDT": "E68080",
    "ENH": "E6C280",
    "SLGT": "F7F780",
    "MRGL": "80C580",
    "TSTM": "C1E9C1"
}

risk_pixel_counts = {key: 0 for key in risk_colors}
total_mask_pixels = np.sum(mask_area)

for risk_level, hex_color in risk_colors.items():
    target_rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    match_pixels = np.all(np.abs(outlook_data - target_rgb) <= 40, axis=-1)
    combined = np.logical_and(mask_area, match_pixels)
    risk_pixel_counts[risk_level] = np.sum(combined)

results = []
for level, count in risk_pixel_counts.items():
    percent = (count / total_mask_pixels) * 100 if total_mask_pixels > 0 else 0
    results.append((level, round(percent, 2)))

sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
print(" Risiko-Verteilung in Brandenburg (in %):")
for level, percent in sorted_results:
    print(f"- {level}: {percent:.2f}%")

import pandas as pd
from PIL import Image


stadt_csv_path = script_dir / "brandenburg_staedte.csv"  # <-- Deine CSV mit Stadtkoordinaten
# für die stadtanalyse kann auch wieder die neueste spc-Datei verwendet werden
outlook_image_path_2 = Path(get_latest_spc_file(str(spc_dir)))  # <-- Bild mit Risiko-Farben und blauen Punkten

# Farbdefinitionen mit Varianten für mehr Robustheit
risiko_farben_rgb = {
    (128, 197, 128): "Marginal Risk",     # MRGL
    (247, 247, 128): "Slight Risk",       # SLGT
    (245, 245, 120): "Slight Risk",       # leicht dunkler
    (230, 194, 128): "Enhanced Risk",     # ENH
    (229, 193, 125): "Enhanced Risk",     # Variante
    (230, 128, 128): "Moderate Risk",     # MDT
    (228, 126, 130): "Moderate Risk",     # Variante
    (255, 128, 255): "High Risk",         # HIGH
    (253, 130, 252): "High Risk"          # leicht anders
}



def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb).lower()

def finde_naechste_risiko_farbe(farbe, farben_dict, toleranz):
    for risiko_farbe, risiko_name in farben_dict.items():
        if all(abs(farbe[i] - risiko_farbe[i]) <= toleranz for i in range(3)):
            return risiko_name
    return "Kein Risiko / unbekannt"

def finde_risiko_im_umkreis(x, y, image, farben_dict, radius=3, toleranz=30):
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            try:
                farbe = image.getpixel((x + dx, y + dy))
                risiko = finde_naechste_risiko_farbe(farbe, farben_dict, toleranz)
                if risiko != "Kein Risiko / unbekannt":
                    return risiko
            except IndexError:
                continue
    return "Kein Risiko / unbekannt"


# optionales Stadtkartenbild, passend zur zuletzt verwendeten SPC-Datei
stadt_image_path = None
match = re.search(r"brandenburg-spc(\d+)\.png$", latest_spc.name, re.IGNORECASE)
if match:
    number = match.group(1)
    candidate = spc_dir / f"brandenburg-spc{number}-städte.png"
    if candidate.exists():
        stadt_image_path = candidate
    else:
        print(f"Stadtbild für SPC {number} nicht gefunden ({candidate.name}), überspringe Städte-Analyse.")
else:
    print("Kann SPC-Nummer aus Dateinamen nicht ermitteln, Städte-Analyse übersprungen.")

if stadt_image_path and stadt_image_path.exists():
    image = Image.open(str(stadt_image_path)).convert("RGB")
else:
    image = None

stadt_df = pd.read_csv(str(stadt_csv_path))


ergebnisse = []

if image is not None:
    for _, row in stadt_df.iterrows():
        stadtname = row["stadt"]
        x = int(row["x_pixel"])
        y = int(row["y_pixel"])

        try:
            risiko = finde_risiko_im_umkreis(x, y, image, risiko_farben_rgb)
        except IndexError:
            risiko = "Koordinaten außerhalb des Bildes"

        ergebnisse.append((stadtname, risiko))
else:
    print("Städteanalyse übersprungen, kein Bild vorhanden.")

print(" Risiko-Einschätzung je Stadt:")
for stadt, risiko in ergebnisse:
    farbe = risiko_farben_terminal.get(risiko, Fore.WHITE)  # Default to white if not found
    print(f"- {stadt:20s} -> {farbe}{risiko}{Style.RESET_ALL}")


from collections import defaultdict

# Gruppen vorbereiten
gruppen = defaultdict(list)
for stadt, risiko in ergebnisse:
    if risiko == "Kein Risiko / unbekannt" or risiko == "Koordinaten außerhalb des Bildes":
        continue  # diese Städte nicht einfügen
    gruppen[risiko].append(stadt)

# Reihenfolge für Ausgabe
risiko_reihenfolge = [
    "High Risk",
    "Moderate Risk",
    "Enhanced Risk",
    "Slight Risk",
    "Marginal Risk",
    "Kein Risiko / unbekannt",
    "Koordinaten außerhalb des Bildes"
]

def get_parameter_einschaetzung(risiko):
    """
    Gibt eine detaillierte Einschätzung der atmosphärischen Parameter für das gegebene Risiko zurück.
    """
    if risiko == "High Risk":
        return ">> Extreme Instabilität und hohe Windscherung: CAPE über 2000 J/kg, LI unter -5, Td über 18°C. Superzellen und starke Tornados sehr wahrscheinlich."
    elif risiko == "Moderate Risk":
        return ">> Kräftige Instabilität: CAPE über 1200 J/kg, LI unter -2, Td über 15°C. Rotierende Gewitterzellen mit erhöhtem Tornadorisiko möglich."
    elif risiko == "Enhanced Risk":
        return ">> Ausreichende Instabilität und Scherung: CAPE über 800 J/kg, LI unter -1. Vereinzelte starke Gewitter möglich, lokal mit Rotation."
    elif risiko == "Slight Risk":
        return ">> Mäßige Instabilität: CAPE über 500 J/kg, LI negativ. Einzelne Gewitter möglich, geringe Tornadowahrscheinlichkeit."
    elif risiko == "Marginal Risk":
        return ">> Begrenzte Instabilität: CAPE um 200–400 J/kg, LI meist leicht negativ -1, -2. Meist schwache Gewitterentwicklungen."
    else:
        return ">> Keine nennenswerte Instabilität. Keine gefährlichen Entwicklungen zu erwarten."

def berechne_rotation(shear):
    """
    Berechnet das Rotationsniveau basierend auf der vertikalen Windscherung (shear).
    Gibt das Rotationsniveau und ob Rotation erlaubt ist zurück.
    """
    if shear >= 25:
        rotation_level = "hoch"
    elif shear >= 18:
        rotation_level = "schwach"
    else:
        rotation_level = "keine"

    rotation_erlaubt = shear >= 18
    return rotation_level, rotation_erlaubt

shear_input = float(input("Gib die Windscherung in m/s ein (z. B. 12): "))

if shear_input >= 18:
    rotation_status = "ROTATION: Hohe Windscherung, organisierte Zellen mit Rotation möglich."
elif shear_input >= 12:
    rotation_status = "ROTATION: Schwache Windscherung, vereinzelt Rotation möglich."
else:
    rotation_status = "ROTATION: Zu geringe Scherung für Rotation."



import sys
sys.stdout.reconfigure(encoding='utf-8')

from datetime import datetime, timedelta

# --- SPC Outlook Text ---
print("\n--- SPC Outlook Text ---\n")

# Calculate tomorrow's date
tomorrow_date = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")

for risiko in risiko_reihenfolge:
    staedte = gruppen.get(risiko, [])
    if not staedte:
        continue

    if risiko in ["Kein Risiko / unbekannt", "Koordinaten außerhalb des Bildes"]:
        headline = f"NO SEVERE RISK EXPECTED FOR {tomorrow_date}:"
    else:
        headline = f"THERE IS A {risiko.upper()} OF SEVERE THUNDERSTORMS FOR {tomorrow_date}:"

    print(f"{headline}\n")

    # Add the parameter assessment for the risk level
    if risiko not in ["Kein Risiko / unbekannt", "Koordinaten außerhalb des Bildes"]:
        parameter_einschaetzung = get_parameter_einschaetzung(risiko)
        print(parameter_einschaetzung + "\n")

        # Example shear value (replace with actual shear data if available)
        shear = 20  # Replace with actual shear value
        rotation_level, rotation_erlaubt = berechne_rotation(shear)

        if rotation_level == "hoch":
            rotation_text = "Superzellen mit möglicher Tornadobildung"
        elif rotation_level == "schwach":
            rotation_text = "Vereinzelte Gewitter mit schwacher Rotation möglich, Superzellen möglich"
        else:
            rotation_text = "Keine nennenswerte Rotation erwartet"

        print(f"Rotationspotenzial: {rotation_text}\n")

    # List the cities for the current risk level
    for stadt in sorted(staedte):
        print(f"- {stadt}")
    print()





import pandas as pd


csv_path = script_dir / "geo_brandenburg_output.csv"
df = pd.read_csv(csv_path, sep=",")  




df = pd.read_csv(csv_path)


df.columns = df.columns.str.strip()




if "Stadt" in df.columns:
    df.rename(columns={"Stadt": "stadt"}, inplace=True)




risiko_df = pd.DataFrame(ergebnisse, columns=["stadt", "risiko"])


df = df.merge(risiko_df, on="stadt", how="left")



if "risiko" in df.columns:
    df = df[~df["risiko"].isin(["Kein Risiko / unbekannt", "Koordinaten außerhalb des Bildes"])]
else:
    print("The 'risiko' column is missing after the merge!")

# Farben pro Risiko-Stufe
farben = {
    "High Risk": "magenta",
    "Moderate Risk": "red",
    "Enhanced Risk": "orange",
    "Slight Risk": "yellow",
    "Marginal Risk": "green"
}


df.rename(columns={"Latitude": "lat", "Longitude": "lon"}, inplace=True)



fig = px.scatter_mapbox(
    df,
    lat="lat",
    lon="lon",
    hover_name="stadt",
    hover_data=["Landkreis", "risiko"],
    color="risiko",
    color_discrete_map=farben,
    zoom=7,
    height=700
)

fig.update_layout(mapbox_style="open-street-map")
fig.update_layout(title="SPC Risiko-Level für Städte in Brandenburg", margin={"r":0,"t":30,"l":0,"b":0})
fig.show()





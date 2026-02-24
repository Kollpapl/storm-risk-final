import os
import shutil
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import sys

# ensure Python folder is importable for recentspc
base_path = os.path.dirname(os.path.abspath(__file__))
python_dir = Path(base_path).parent / "Python"
sys.path.insert(0, str(python_dir))
from recentspc import get_latest_spc_file

bericht_datum = datetime.now() + timedelta(days=1)

parser = argparse.ArgumentParser()
parser.add_argument(
    '--day',
    choices=['0', '1', '2'],
    default='0',
    help="Forecast für Day 0 (heute), Day 1 (morgen) oder Day 2 (übermorgen)"
)
args = parser.parse_args()


if args.day == '0':
    bericht_datum = datetime.now()
elif args.day == '1':
    bericht_datum = datetime.now() + timedelta(days=1)
else:  # '2'
    bericht_datum = datetime.now() + timedelta(days=2)

base_path = os.path.dirname(os.path.abspath(__file__))


default_spc_dir = Path(base_path).parent / "SPC" / "Exports"
try:
    spc_path = Path(get_latest_spc_file(str(default_spc_dir)))
    quellbild = str(spc_path)
except Exception:
   
    quellbild = os.path.join(base_path, "brandebourg.png")
    print("Hinweis: keine SPC-Datei gefunden, verwende brandebourg.png")


zielordner = os.path.join(base_path, "Severe Weather Outlook", bericht_datum.strftime("%Y-%m-%d"))
os.makedirs(zielordner, exist_ok=True)


markdown_inhalt = f"""# Severe Weather Outlook – {bericht_datum.strftime('%d. %B %Y')}

![SPC Karte](base_map.png)

**Risk Level:** Kein Risiko

Parameter wie CAPE von 300 J/kg und eine stabile Schichtung von >9 Lifted Index deuten auf kein Risiko hin.



---

*Issued by BrandenCast – {datetime.now().strftime('%d.%m.%Y | %H:%M Uhr')}*
"""

markdown_pfad = os.path.join(zielordner, "outlook.md")
with open(markdown_pfad, "w", encoding="utf-8") as f:
    f.write(markdown_inhalt)



zielbild = os.path.join(zielordner, "base_map.png")
shutil.copy(quellbild, zielbild)

print(f"Bericht erstellt unter: {zielordner}")

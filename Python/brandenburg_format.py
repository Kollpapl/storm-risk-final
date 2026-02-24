import csv
import os
csv_path = "geo_brandenburg_output.csv"

stadt_daten = [
    ("Potsdam", "Potsdam", 52.3906, 13.0645),
    ("Brandenburg an der Havel", "Brandenburg an der Havel", 52.4125, 12.5316),
    ("Cottbus", "Cottbus", 51.7563, 14.3329),
    ("Frankfurt (Oder)", "Frankfurt (Oder)", 52.3471, 14.5500),
    ("Barnim", "Eberswalde", 52.8333, 13.8167),
    ("Barnim", "Bernau bei Berlin", 52.6802, 13.5879),
    ("Barnim", "Panketal", 52.6333, 13.5167),
    ("Dahme-Spreewald", "Lübben", 51.9421, 13.8962),
    ("Dahme-Spreewald", "Königs Wusterhausen", 52.2966, 13.6347),
    ("Dahme-Spreewald", "Zeuthen", 52.3667, 13.6167),
    ("Elbe-Elster", "Finsterwalde", 51.6281, 13.7042),
    ("Elbe-Elster", "Herzberg (Elster)", 51.6867, 13.2392),
    ("Elbe-Elster", "Bad Liebenwerda", 51.5167, 13.3833),
    ("Havelland", "Falkensee", 52.5653, 13.0937),
    ("Havelland", "Rathenow", 52.6064, 12.3369),
    ("Havelland", "Nauen", 52.6084, 12.8746),
    ("Märkisch-Oderland", "Strausberg", 52.5786, 13.8875),
    ("Märkisch-Oderland", "Seelow", 52.5333, 14.3833),
    ("Märkisch-Oderland", "Bad Freienwalde", 52.7833, 14.0333),
    ("Oberhavel", "Oranienburg", 52.7540, 13.2406),
    ("Oberhavel", "Hennigsdorf", 52.6333, 13.2000),
    ("Oberhavel", "Velten", 52.6833, 13.1833),
    ("Oberspreewald-Lausitz", "Senftenberg", 51.5167, 14.0167),
    ("Oberspreewald-Lausitz", "Lauchhammer", 51.4833, 13.7667),
    ("Oberspreewald-Lausitz", "Großräschen", 51.5924, 14.0039),
    ("Oder-Spree", "Fürstenwalde", 52.3667, 14.0667),
    ("Oder-Spree", "Eisenhüttenstadt", 52.1500, 14.6333),
    ("Oder-Spree", "Beeskow", 52.1667, 14.2500),
    ("Ostprignitz-Ruppin", "Neuruppin", 52.9281, 12.8037),
    ("Ostprignitz-Ruppin", "Wittstock/Dosse", 53.1583, 12.4833),
    ("Ostprignitz-Ruppin", "Kyritz", 52.9333, 12.4000),
    ("Potsdam-Mittelmark", "Bad Belzig", 52.1380, 12.5884),
    ("Potsdam-Mittelmark", "Teltow", 52.4030, 13.2763),
    ("Potsdam-Mittelmark", "Werder (Havel)", 52.3833, 12.9333),
    ("Prignitz", "Wittenberge", 53.0058, 11.7508),
    ("Prignitz", "Perleberg", 53.0667, 11.8667),
    ("Prignitz", "Pritzwalk", 53.1500, 12.1667),
    ("Spree-Neiße", "Forst (Lausitz)", 51.7333, 14.6333),
    ("Spree-Neiße", "Spremberg", 51.5756, 14.3814),
    ("Spree-Neiße", "Guben", 51.9500, 14.7167),
    ("Teltow-Fläming", "Luckenwalde", 52.0833, 13.1667),
    ("Teltow-Fläming", "Jüterbog", 51.9965, 13.0792),
    ("Teltow-Fläming", "Rangsdorf", 52.3000, 13.4333),
    ("Uckermark", "Prenzlau", 53.3167, 13.8667),
    ("Uckermark", "Templin", 53.1167, 13.5000),
    ("Uckermark", "Schwedt", 53.0667, 14.2667),
]

if not os.access(csv_path, os.W_OK):
    print(f"Fehler: Die Datei {csv_path} ist entweder schreibgeschützt oder der Pfad existiert nicht.")
else:
    try:
        # CSV-Datei öffnen und schreiben
        print(stadt_daten)
        with open(csv_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Landkreis", "Stadt", "Latitude", "Longitude"])  # Header schreiben
            writer.writerows(stadt_daten)  # Daten schreiben
        print("CSV-Datei erfolgreich erstellt!")
    except Exception as e:
        print(f"Fehler beim Schreiben der Datei: {e}")
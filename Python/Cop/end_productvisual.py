import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import contextily as cx
from shapely.geometry import Point

# === Lese eine Risiko-Datei ein ===
df = pd.read_csv("ergebnisse/risiko_2022_06.csv")

# === Umwandeln in GeoDataFrame ===
df['geometry'] = df.apply(lambda row: Point(row['laenge'], row['breite']), axis=1)
gdf = gpd.GeoDataFrame(df, geometry='geometry', crs="EPSG:4326")

# === Konvertieren in Web-Mercator (für Basemap) ===
gdf = gdf.to_crs(epsg=3857)

# === Farben definieren ===
farben = {
    "NO RISK": "white",         # Optional: gar nicht anzeigen
    "MARGINAL": "#d2eafc",
    "SLIGHT": "#7ac7f5",
    "ENHANCED": "#ffa500",
    "MODERATE": "#ff0000",
    "HIGH": "#8b0000"
}

# === Filtern auf Risiko ≠ NO RISK ===
gdf_risiko = gdf[gdf['risiko_stufe'] != "NO RISK"]

# === Plotten ===
fig, ax = plt.subplots(figsize=(12, 10))
if not gdf_risiko.empty:
    gdf_risiko.plot(ax=ax, column='risiko_stufe', categorical=True, legend=True,
                    markersize=70, cmap='Set1', edgecolor='black')

    cx.add_basemap(ax, source=cx.providers.OpenStreetMap.Mapnik)
    ax.set_title("Risikokarte für 2023-05-01", fontsize=16)
    ax.axis("off")
    plt.tight_layout()
    plt.show()
else:
    print("Keine Risikowerte vorhanden für diesen Tag. Nur 'NO RISK' gefunden.")

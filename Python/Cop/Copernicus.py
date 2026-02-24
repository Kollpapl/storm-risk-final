import os
import cdsapi
import xarray as xr
import pandas as pd
import matplotlib.pyplot as plt

# ================================
# Konfiguration
jahr = 2023
monate = [9,10,11,12]  # anpassen!
speicherort = "C:/Users/Lenny/Desktop/Python/Python"
ergebnisordner = os.path.join(speicherort, "ergebnisse")
os.makedirs(ergebnisordner, exist_ok=True)

# ================================
# 1. Download-Schritt
def download_netcdf(jahr, monat):
    dateiname = f"brandenburg-{jahr}-{monat:02}.nc"
    pfad = os.path.join(speicherort, dateiname)

    if os.path.exists(pfad):
        print(f"{dateiname} bereits vorhanden.")
        return pfad

    print(f"Starte Download für {dateiname}...")
    c = cdsapi.Client()
    c.retrieve(
        'reanalysis-era5-single-levels',
        {
            'product_type': 'reanalysis',
            'variable': [
                'convective_available_potential_energy',
                '2m_dewpoint_temperature',
                'surface_pressure',
                '2m_temperature'
            ],
            'year': str(jahr),
            'month': f"{monat:02}",
            'day': [f"{i:02}" for i in range(1, 32)],
            'time': ['00:00', '06:00', '12:00', '18:00'],
            'area': [53.5, 11.3, 51.3, 14.8],
            'format': 'netcdf',
        },
        target=pfad
    )
    print(f"Fertig: {dateiname}")
    return pfad

# ================================
# 2. Analyse-Schritt
def analysiere_netcdf(pfad, jahr, monat):
    ds = xr.open_dataset(pfad)

    ds['t2m'] = ds['t2m'] - 273.15
    ds['d2m'] = ds['d2m'] - 273.15

    records = []
    for time in ds['valid_time'].values:
        for lat in ds['latitude'].values:
            for lon in ds['longitude'].values:
                try:
                    cape = ds.sel(valid_time=time, latitude=lat, longitude=lon, method='nearest')['cape'].values.item()
                    t2m = ds.sel(valid_time=time, latitude=lat, longitude=lon, method='nearest')['t2m'].values.item()
                    d2m = ds.sel(valid_time=time, latitude=lat, longitude=lon, method='nearest')['d2m'].values.item()
                    sp = ds.sel(valid_time=time, latitude=lat, longitude=lon, method='nearest')['sp'].values.item()
                    

                    records.append({
                        'zeit': pd.to_datetime(time),
                        'breite': lat,
                        'laenge': lon,
                        'cape': cape,
                        't2m': t2m,
                        'd2m': d2m,
                        'sp': sp
                        
                    })
                except:
                    continue

    df = pd.DataFrame(records)
    df['risiko_stufe'] = df.apply(stufe, axis=1)

    ausgabe_pfad = os.path.join(ergebnisordner, f"risiko_{jahr}_{monat:02}.csv")
    df.to_csv(ausgabe_pfad, index=False)
    print(f"Analyse gespeichert unter: {ausgabe_pfad}")
    
    return df


def stufe(row):
    cape = row['cape']
    t2m = row['t2m']  # Temperatur in °C
    d2m = row['d2m']  # Taupunkt in °C
    sp = row['sp'] / 100  # Umrechnung in hPa
    

    # High Risk - sehr instabil, feucht und wenig Bewölkung
    if cape > 3000 and d2m > 18 and t2m > 25 and sp > 1000:
        return 'HIGH'
    # Moderate Risk - typisches Schwergewitter Setup
    elif cape > 2000 and d2m > 16 and t2m > 24:
        return 'MODERATE'
    # Enhanced Risk - instabil, feucht und wenig Bewölkung
    elif cape > 1500 and d2m > 14 and t2m > 22: 
        return 'ENHANCED'   
    # Slight Risk - mögliches Gewitter Setup
    elif cape > 1000 and d2m > 12 and t2m > 20:
        return 'SLIGHT'
    # Marginal Risk - begrenzt instabil
    elif cape > 500:
        return 'MARGINAL'
    # Kein Risiko
    else:
        return 'NO RISK'

    df['risiko_stufe'] = df.apply(stufe, axis=1)
    ausgabe_pfad = os.path.join(ergebnisordner, f"risiko_{jahr}_{monat:02}.csv")
    df.to_csv(ausgabe_pfad, index=False)
    print(f"Analyse gespeichert unter: {ausgabe_pfad}")

    return df


# ================================
# 3. Visualisierung (optional)
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import contextily as ctx

farben = {
    'MARGINAL': 'yellow',
    'SLIGHT': 'orange',
    'ENHANCED': 'orangered',
    'MODERATE': 'red',
    'HIGH': 'purple'
}

for monat in monate:
    pfad = download_netcdf(jahr, monat)
    df = analysiere_netcdf(pfad, jahr, monat)

    # Nur relevante Stufen visualisieren
    df_mod = df[df['risiko_stufe'] != 'NO RISK']

    if not df_mod.empty:
        # Geo-Daten einlesen und vorbereiten
        geo = pd.read_csv("geo_brandenburg_output.csv")
        geo.rename(columns={"Latitude": "lat", "Longitude": "lon"}, inplace=True)

        # Merge anhand von Koordinaten oder alternativ Stadtname, falls vorhanden
        df_merged = pd.merge(df_mod, geo, left_on=['breite', 'laenge'], right_on=['lat', 'lon'], how='inner')

        # GeoDataFrame erstellen
        gdf = gpd.GeoDataFrame(
            df_merged,
            geometry=gpd.points_from_xy(df_merged['lon'], df_merged['lat']),
            crs="EPSG:4326"
        ).to_crs(epsg=3857)  # für Web-Karten

        # Plotten auf echter Karte
        fig, ax = plt.subplots(figsize=(10, 10))
        for stufe, farbe in farben.items():
            subset = gdf[gdf['risiko_stufe'] == stufe]
            if not subset.empty:
                subset.plot(ax=ax, markersize=80, color=farbe, label=stufe, alpha=0.7, edgecolor='black')

        ctx.add_basemap(ax)  # Kontextkarte hinzufügen
        plt.legend()
        plt.title(f"Gewitterrisiko (SPC) - {monat} {jahr}")
        plt.axis('off')
        plt.tight_layout()
        plt.show()



# ================================
# MASTER-RUN
for monat in monate:
    pfad = download_netcdf(jahr, monat)
    df = analysiere_netcdf(pfad, jahr, monat)


# runne danach noch das end visual tool!

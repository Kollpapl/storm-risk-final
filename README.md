# storm-risk

a small python tool that estimates the thunderstorm risk for Brandenburg, using the risk levels of the american SPC (Storm Prediction Center)

you type in some weather values, get a risk level, and can draw it on a map

I presented it at Jugend forscht 2026

![screenshot](screenshot.png)

(the window is in german)

## how to install

I struggled a lot with pip when I started, so here is every step

**1) install python**

get it from [python.org](https://www.python.org/downloads/) and tick the box **"Add Python to PATH"** in the installer, otherwise the terminal won't find python

**2) download the project**

click the green "Code" button, then "Download ZIP", and unzip it

**3) open a terminal in the `Python` folder**

on windows: open the folder, click on the address bar, type `cmd` and hit enter

**4) install the packages**

```
python -m pip install pandas scikit-learn pillow colorama "plotly<7"
```

plotly has to be older than version 7, otherwise the map in `analyse.py` crashes

you don't need the `requirements.txt`, there is way more in it than the tool uses

## if pip doesn't work

- **"pip is not recognized"**: use `python -m pip` instead of `pip`
- **"python is not recognized"**: the box from step 1 wasn't ticked, run the installer again, or try `py` instead of `python`
- **"No module named ..."**: pip probably installed it for a different python version, use `python -m pip` here too
- **"externally-managed-environment"** (linux): run this first, then step 4 again

```
python -m venv venv
source venv/bin/activate
```

- **"No module named tkinter"** (linux): install `python3-tk` (ubuntu, mint) or `tk` (arch)

## how to use it

### calculator

```
python Rechner_v2.py
```

| field | what it is | example |
|---|---|---|
| CAPE | energy in the air, more = stronger storms | 1500 |
| Temperatur | temperature in °C | 28 |
| Taupunkt | dew point in °C, how humid the air is | 17 |
| Lifted Index | how unstable the air is, negative = unstable | -4 |
| Shear | how much the wind changes with height, in m/s | 22 |
| TCC | cloud cover in % | 20 |
| CIN | what holds the storms back | -20 |

click **"Risiko berechnen"**, with the example values you get MODERATE and a red shape on the map

- drag a point to move it
- double click on a line to add a point
- right click on a point to delete it

**"Exportieren"** saves the map in `SPC/Exports`

if the icons on the right are missing on linux, rename the folder `Risk_Images` to `risk_images`

### analysis

```
python analyse.py
```

takes your newest map, asks for the wind shear, and shows how much of Brandenburg is in which risk level and which cities are affected, then it opens a map in the browser

![example map](SPC/Exports/brandenburg-spc14-st%C3%A4dte.png)

## risk levels

from low to high: MARGINAL, SLIGHT, ENHANCED, MODERATE, HIGH

## other files

- `Python/Cop/Copernicus.py` downloads past weather data for Brandenburg (ERA5), you need a free Copernicus account and have to change the folder path at the top
- `SPC/outlooktext.py` creates a short report with your newest map, the text is a template, so you have to edit it yourself

## note

this is a hobby project and not an official forecast, for real warnings check the [DWD](https://www.dwd.de)

map outline: d-maps.com

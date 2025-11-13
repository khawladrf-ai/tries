import xarray as xr
import pandas as pd
import json

# Charger Zarr
ds = xr.open_zarr("data.zarr")

# Convertir en DataFrame (exemple pour d2m et sst)
df = ds.to_dataframe().reset_index()

# Sauvegarder en JSON pour le front-end
df.to_json("data.json", orient="records", date_format="iso")
print("✅ JSON créé : data.json")

import xarray as xr
import pandas as pd
import json

# Charger le Zarr
ds = xr.open_zarr("data.zarr")

# Par exemple, extraire la variable 'd2m' pour un seul timestep
# Ici : timestep 0
d2m_slice = ds['d2m'].isel(time=0).to_dataframe().reset_index()

# Convertir en JSON
d2m_slice.to_json("data.json", orient="records")
print("✅ JSON créé !")

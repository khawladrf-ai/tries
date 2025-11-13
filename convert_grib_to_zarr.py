import xarray as xr
import os

# === Paramètres ===
grib_file = "data.grib"      # nom de ton fichier GRIB
zarr_output = "data.zarr"    # dossier de sortie Zarr

print("📥 Lecture du fichier GRIB...")
try:
    ds = xr.open_dataset(
        grib_file,
        engine="cfgrib",
        backend_kwargs={'indexpath': ''}  # évite les fichiers d'index externes
    )
    print("✅ Fichier GRIB chargé avec succès !")
    print("Variables disponibles :", list(ds.data_vars.keys()))
    print("Dimensions :", ds.dims)

    # Conversion sans chunk (pas besoin de Dask actif)
    print("💾 Conversion directe vers Zarr...")
    ds.to_zarr(zarr_output, mode="w", consolidated=True)
    print(f"✅ Conversion terminée avec succès !\n📂 {os.path.abspath(zarr_output)}")

except Exception as e:
    print(f"❌ Erreur: {e}")
    print("❌ La conversion a échoué.")
    print(ds.data_vars)
print(ds.dims)



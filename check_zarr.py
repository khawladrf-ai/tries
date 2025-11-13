import xarray as xr
import os
import numpy as np

def check_zarr_structure():
    zarr_path = "data.zarr"
    
    print("🔍 Diagnostic de la structure Zarr...")
    print(f"📁 Chemin: {zarr_path}")
    
    if not os.path.exists(zarr_path):
        print("❌ Fichier Zarr non trouvé!")
        print("💡 Vérifiez que le fichier 'data.zarr' existe dans le dossier courant")
        return
    
    try:
        print("📖 Ouverture du dataset Zarr...")
        ds = xr.open_zarr(zarr_path)
        
        print("✅ Structure du dataset Zarr:")
        
        # Afficher les dimensions de manière sécurisée
        print(f"Dimensions:")
        for dim_name, dim_size in ds.dims.items():
            print(f"  {dim_name}: {dim_size}")
        
        print(f"Coordonnées: {list(ds.coords.keys())}")
        print(f"Variables: {list(ds.variables.keys())}")
        
        print("\n📊 Détail des variables:")
        for var in ds.variables:
            # APPROCHE SÉCURISÉE : utiliser directement les attributs sans conversion
            dims_tuple = ds[var].dims
            shape_tuple = ds[var].shape
            print(f"  {var}: dims={dims_tuple} - shape={shape_tuple}")
        
        if 'time' in ds.coords:
            times = ds.time.values
            print(f"\n🕒 Plage temporelle: {len(times)} pas de temps")
            print(f"   Premier: {times[0]}")
            print(f"   Dernier: {times[-1]}")
        
        # Test des données de température
        temp_vars = ['d2m', 't2m', 'temperature', 'temp', 'sst']
        available_temp_vars = [var for var in temp_vars if var in ds.variables]
        
        if available_temp_vars:
            print(f"\n🌡️ Variables de température disponibles: {available_temp_vars}")
            for temp_var in available_temp_vars:
                try:
                    # Prendre le premier pas de temps
                    sample_data = ds[temp_var].isel(time=0)
                    min_val = np.nanmin(sample_data.values)
                    max_val = np.nanmax(sample_data.values)
                    mean_val = np.nanmean(sample_data.values)
                    print(f"   {temp_var}:")
                    print(f"      min={min_val:.2f}, max={max_val:.2f}, mean={mean_val:.2f}")
                    print(f"      unité: {'Kelvin' if mean_val > 200 else 'Celsius'}")
                except Exception as e:
                    print(f"   ❌ Erreur lecture {temp_var}: {e}")
        else:
            print(f"\n⚠️ Aucune variable de température standard trouvée")
            print(f"   Variables disponibles: {list(ds.variables.keys())}")
            
            # Afficher les 5 premières variables disponibles
            print(f"   Premieres variables disponibles:")
            for var in list(ds.variables.keys())[:5]:
                print(f"      {var}: {ds[var].dims} - {ds[var].shape}")
        
        # Afficher les attributs globaux
        if hasattr(ds, 'attrs') and ds.attrs:
            print(f"\n📋 Attributs globaux:")
            for key, value in ds.attrs.items():
                print(f"   {key}: {value}")
        
        print("\n🎯 Test de lecture des données...")
        # Tester la lecture d'un échantillon
        try:
            first_var = list(ds.variables.keys())[0]
            if 'time' in ds[first_var].dims:
                sample = ds[first_var].isel(time=0)
                print(f"✅ Lecture réussie de '{first_var}' - shape: {sample.shape}")
                
                # Afficher les noms des dimensions
                print(f"   Dimensions: {sample.dims}")
                
                # Afficher un aperçu des valeurs
                if sample.size > 0:
                    flat_values = sample.values.flatten()
                    valid_values = flat_values[~np.isnan(flat_values)]
                    if len(valid_values) > 0:
                        print(f"   Valeurs: {len(valid_values)} points valides")
                        print(f"   Plage: {np.min(valid_values):.2f} à {np.max(valid_values):.2f}")
            else:
                sample = ds[first_var]
                print(f"✅ Lecture réussie de '{first_var}' (sans dimension temps) - shape: {sample.shape}")
                
        except Exception as e:
            print(f"❌ Erreur lecture échantillon: {e}")
            
        print("\n🔍 Test des coordonnées...")
        # Vérifier les systèmes de coordonnées
        coord_systems = [
            ('latitude', 'longitude'),
            ('lat', 'lon'), 
            ('y', 'x'),
            ('rlat', 'rlon')
        ]
        
        for lat_name, lon_name in coord_systems:
            if lat_name in ds.coords and lon_name in ds.coords:
                print(f"✅ Système de coordonnées trouvé: {lat_name}/{lon_name}")
                lat_vals = ds[lat_name].values
                lon_vals = ds[lon_name].values
                print(f"   {lat_name}: {len(lat_vals)} valeurs, de {lat_vals[0]:.2f} à {lat_vals[-1]:.2f}")
                print(f"   {lon_name}: {len(lon_vals)} valeurs, de {lon_vals[0]:.2f} à {lon_vals[-1]:.2f}")
                break
        else:
            print("❌ Aucun système de coordonnées standard trouvé")
            print(f"   Coordonnées disponibles: {list(ds.coords.keys())}")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_zarr_structure()
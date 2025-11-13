from flask import Flask, jsonify, send_from_directory
import xarray as xr
import os
import json
import numpy as np

app = Flask(__name__)

# Configuration des chemins
ZARR_PATH = "data.zarr"

# Définition des régions du Maroc
regions_maroc = {
    "Tanger-Tétouan-Al Hoceïma": {"lat": 35.7595, "lon": -5.8340, "bounds": [35.0, -6.5, 36.0, -5.0]},
    "L'Oriental": {"lat": 34.6819, "lon": -2.9276, "bounds": [33.5, -4.0, 35.5, -1.5]},
    "Fès-Meknès": {"lat": 33.9794, "lon": -4.8734, "bounds": [33.0, -6.0, 34.5, -4.0]},
    "Rabat-Salé-Kénitra": {"lat": 34.0209, "lon": -6.8416, "bounds": [33.5, -7.5, 34.5, -6.0]},
    "Béni Mellal-Khénifra": {"lat": 32.3373, "lon": -6.3498, "bounds": [31.5, -7.0, 33.0, -5.5]},
    "Casablanca-Settat": {"lat": 33.5731, "lon": -7.5898, "bounds": [32.5, -8.5, 34.0, -7.0]},
    "Marrakech-Safi": {"lat": 31.6295, "lon": -8.0089, "bounds": [30.5, -9.5, 32.5, -7.0]},
    "Drâa-Tafilalet": {"lat": 31.1497, "lon": -5.3216, "bounds": [30.0, -6.5, 32.0, -4.0]},
    "Souss-Massa": {"lat": 30.2756, "lon": -9.3845, "bounds": [29.5, -10.0, 31.0, -8.5]},
    "Guelmim-Oued Noun": {"lat": 28.9884, "lon": -10.0527, "bounds": [28.0, -11.0, 30.0, -9.0]},
    "Laâyoune-Sakia El Hamra": {"lat": 27.1500, "lon": -13.2000, "bounds": [26.0, -14.5, 28.5, -12.0]},
    "Dakhla-Oued Ed-Dahab": {"lat": 23.7140, "lon": -15.9250, "bounds": [22.0, -17.0, 25.0, -14.5]}
}

@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

@app.route('/api/data/<variable>/<int:year>/<int:month>/<int:day>/<int:hour>')
def get_weather_data(variable, year, month, day, hour):
    try:
        if not os.path.exists(ZARR_PATH):
            return jsonify({'error': f'Fichier Zarr non trouvé: {ZARR_PATH}'}), 404
        
        print(f"📖 Chargement des données: {variable} pour {year}-{month:02d}-{day:02d} {hour:02d}:00")
        
        ds = xr.open_zarr(ZARR_PATH)
        
        if variable not in ds.variables:
            available_vars = list(ds.variables.keys())
            return jsonify({'error': f'Variable "{variable}" non trouvée. Variables disponibles: {available_vars}'}), 404
        
        target_time = f"{year}-{month:02d}-{day:02d}T{hour:02d}:00:00"
        
        try:
            selected_data = ds[variable].sel(time=target_time, method='nearest')
            actual_time = str(selected_data.time.values)
            print(f"✅ Données trouvées pour: {actual_time}")
            
        except KeyError:
            available_times = ds.time.values
            return jsonify({'error': f'Aucune donnée trouvée pour {target_time}. Temps disponibles: {available_times[:5]}...'}), 404
        
        data = {
            'variable': variable,
            'timestamp': actual_time,
            'values': selected_data.values.tolist(),
            'success': True
        }
        
        coord_names = {
            'lat': ['latitude', 'lat', 'y'],
            'lon': ['longitude', 'lon', 'x']
        }
        
        for coord_type, possible_names in coord_names.items():
            for name in possible_names:
                if name in ds.coords:
                    data[coord_type + 's'] = ds[name].values.tolist()
                    break
        
        return jsonify(data)
        
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        return jsonify({'error': f'Erreur serveur: {str(e)}'}), 500

@app.route('/api/regions')
def get_regions_stats():
    try:
        if not os.path.exists(ZARR_PATH):
            return jsonify({'error': f'Fichier Zarr non trouvé: {ZARR_PATH}'}), 404
        
        print("📊 Calcul des statistiques par région...")
        ds = xr.open_zarr(ZARR_PATH)
        
        regions_stats = {}
        latest_time = ds.time.values[-1]
        latest_data = ds.sel(time=latest_time)
        print(f"🕒 Utilisation des données du: {latest_time}")
        
        for region_name, region_info in regions_maroc.items():
            try:
                print(f"🔍 Traitement de la région: {region_name}")
                bounds = region_info['bounds']
                
                lat_coords = ['latitude', 'lat', 'y']
                lon_coords = ['longitude', 'lon', 'x']
                
                lat_name = next((name for name in lat_coords if name in latest_data.coords), None)
                lon_name = next((name for name in lon_coords if name in latest_data.coords), None)
                
                if not lat_name or not lon_name:
                    raise ValueError("Coordonnées latitude/longitude non trouvées")
                
                region_data = latest_data.sel(
                    **{lat_name: slice(bounds[0], bounds[2]),
                       lon_name: slice(bounds[1], bounds[3])}
                )
                
                temp_vars = ['d2m', 't2m', 'temperature', 'temp']
                temp_var = next((var for var in temp_vars if var in region_data.variables), None)
                
                if temp_var:
                    temp_data = region_data[temp_var]
                    temp_values = temp_data.values
                    
                    if np.nanmean(temp_values) > 200:
                        temp_values = temp_values - 273.15
                        print(f"🌡️ Conversion Kelvin -> Celsius pour {region_name}")
                    
                    valid_temps = temp_values[~np.isnan(temp_values)]
                    
                    if len(valid_temps) > 0:
                        regions_stats[region_name] = {
                            'mean_temp': float(np.nanmean(valid_temps)),
                            'min_temp': float(np.nanmin(valid_temps)),
                            'max_temp': float(np.nanmax(valid_temps)),
                            'data_points': len(valid_temps),
                            'center': region_info,
                            'source': 'données réelles'
                        }
                    else:
                        raise ValueError("Aucune donnée valide dans la région")
                else:
                    raise ValueError(f"Aucune variable de température trouvée")
                    
            except Exception as region_error:
                print(f"⚠️ Erreur région {region_name}: {region_error}")
                base_temp = 20 + (region_info['lat'] - 30) * 0.6
                regions_stats[region_name] = {
                    'mean_temp': round(base_temp, 1),
                    'min_temp': round(base_temp - 5, 1),
                    'max_temp': round(base_temp + 5, 1),
                    'data_points': 0,
                    'center': region_info,
                    'source': 'données simulées (fallback)',
                    'note': str(region_error)
                }
        
        print("✅ Statistiques calculées avec succès")
        return jsonify(regions_stats)
        
    except Exception as e:
        print(f"❌ Erreur statistiques: {str(e)}")
        return jsonify({'error': f'Erreur statistiques: {str(e)}'}), 500

@app.route('/api/info')
def get_dataset_info():
    try:
        if not os.path.exists(ZARR_PATH):
            return jsonify({'error': 'Fichier Zarr non trouvé'}), 404
        
        ds = xr.open_zarr(ZARR_PATH)
        
        # CORRECTION: Conversion sécurisée des dimensions
        dimensions = {str(k): int(v) for k, v in ds.dims.items()}
        
        info = {
            'variables': list(ds.variables.keys()),
            'coordinates': list(ds.coords.keys()),
            'dimensions': dimensions,  # Utiliser la version corrigée
            'time_range': {
                'first': str(ds.time.values[0]) if 'time' in ds.coords else 'N/A',
                'last': str(ds.time.values[-1]) if 'time' in ds.coords else 'N/A',
                'count': len(ds.time.values) if 'time' in ds.coords else 0
            }
        }
        
        return jsonify(info)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🌍 Démarrage du Dashboard Météorologique...")
    print(f"📁 Chemin données Zarr: {ZARR_PATH}")
    
    if os.path.exists(ZARR_PATH):
        try:
            ds = xr.open_zarr(ZARR_PATH)
            print("✅ Structure Zarr valide")
            print(f"   Variables: {list(ds.variables.keys())}")
            # CORRECTION: Affichage sécurisé des dimensions
            dims_str = ", ".join([f"{k}: {v}" for k, v in ds.dims.items()])
            print(f"   Dimensions: {dims_str}")
        except Exception as e:
            print(f"❌ Erreur lecture Zarr: {e}")
    else:
        print("❌ Fichier Zarr non trouvé")
    
    print("🚀 Serveur démarré sur http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
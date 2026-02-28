import json
import os

class ConfigManager:
    def __init__(self, plugin_dir):
        self.config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')
        self.config = self._load_config()

    def _load_config(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}

    def get_geoserver_config(self):
        return self.config.get("geoserver", {})

    def get_postgis_config(self):
        return self.config.get("postgis", {})

    def get_base_table_for_mv(self, mv_layer_name):
        """
        Returns base table information for a given MV layer name.
        Expected structure in config.json:
        {
            "mv_to_base_table_mapping": {
                "nama_mv_layer_qgis": {
                    "wfs_url": "http://localhost:8080/geoserver/wfs",
                    "typename": "workspace:nama_tabel_dasar"
                }
            }
        }
        """
        return self.config.get("mv_to_base_table_mapping", {}).get(mv_layer_name)

    def get_paths_config(self):
        return self.config.get("paths", {})

    def save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=4)

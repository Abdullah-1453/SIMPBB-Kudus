import psycopg2
import requests
import json
from qgis.PyQt.QtWidgets import QMessageBox
from qgis.core import Qgis

def get_postgis_connection(config_manager, parent=None):
    db_config = config_manager.config.get("postgis")
    if not db_config:
        QMessageBox.critical(parent, "Error Konfigurasi", "Konfigurasi PostGIS tidak ditemukan di config.json.")
        return None

    try:
        conn = psycopg2.connect(
            host=db_config.get("host"),
            port=db_config.get("port"),
            database=db_config.get("database"),
            user=db_config.get("user"),
            password=db_config.get("password")
        )
        return conn
    except Exception as e:
        QMessageBox.critical(parent, "Koneksi Database Gagal", f"Gagal terhubung ke PostGIS: {e}")
        return None

def clear_geoserver_cache(config_manager, parent=None):
    geoserver_config = config_manager.config.get("geoserver")
    if not geoserver_config:
        QMessageBox.critical(parent, "Error Konfigurasi", "Konfigurasi GeoServer tidak ditemukan di config.json.")
        return False

    geoserver_url = geoserver_config.get("url")
    username = geoserver_config.get("username")
    password = geoserver_config.get("password")

    if not geoserver_url or not username or not password:
        QMessageBox.critical(parent, "Error Konfigurasi", "URL, username, atau password GeoServer tidak lengkap di config.json.")
        return False

    # URL untuk membersihkan cache semua layer
    # Anda mungkin ingin membersihkan cache layer spesifik saja untuk performa lebih baik
    # Contoh: f"{geoserver_url}/rest/layers/workspace:layername/clear.json"
    clear_cache_url = f"{geoserver_url}/rest/reload?reset=true"

    try:
        response = requests.post(clear_cache_url, auth=(username, password))
        response.raise_for_status() # Akan memunculkan HTTPError untuk status kode 4xx/5xx
        QMessageBox.information(None, "Cache GeoServer", "Cache GeoServer berhasil dibersihkan.")
        return True
    except requests.exceptions.RequestException as e:
        QMessageBox.critical(parent, "Error Cache GeoServer", f"Gagal membersihkan cache GeoServer: {e}")
        return False

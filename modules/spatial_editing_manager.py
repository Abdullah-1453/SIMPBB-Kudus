"""
SpatialEditingManager — Core engine for all spatial editing operations.

All operations run directly against the base table (pbb.objek_pajak)
via psycopg2 SQL, bypassing QGIS editing buffer (since MVs are read-only).
"""

import psycopg2
from qgis.core import Qgis, QgsWkbTypes
from qgis.PyQt.QtWidgets import QMessageBox

from .db_utils import get_postgis_connection, clear_geoserver_cache
from . import activity_logger


class SpatialEditingManager:
    """Manages all spatial editing operations against PostGIS base table."""

    def __init__(self, iface, config_manager):
        self.iface = iface
        self.config_manager = config_manager
        self._bt = config_manager.config.get("base_table", {})
        self.schema = self._bt.get("schema", "pbb")
        self.table = self._bt.get("table", "objek_pajak")
        self.geom_col = self._bt.get("geometry_column", "geom")
        self.pk = self._bt.get("primary_key", "dnop")
        self.srid = self._bt.get("srid", 4326)
        self.fq_table = f'"{self.schema}"."{self.table}"'

    # ------------------------------------------------------------------
    #  Connection helper
    # ------------------------------------------------------------------
    def _get_conn(self):
        """Return a psycopg2 connection from config."""
        return get_postgis_connection(self.config_manager, self.iface.mainWindow())

    # ------------------------------------------------------------------
    #  Topology validation
    # ------------------------------------------------------------------
    def validate_topology(self, wkt_geom, exclude_dnop=None):
        """
        Check if a geometry overlaps any existing polygon in the base table.
        Returns (is_valid: bool, overlapping_dnops: list[str]).
        """
        conn = self._get_conn()
        if not conn:
            return False, []

        try:
            cur = conn.cursor()
            sql = (
                f"SELECT {self.pk} FROM {self.fq_table} "
                f"WHERE ST_Intersects({self.geom_col}, ST_GeomFromText(%s, %s)) "
                f"AND NOT ST_Touches({self.geom_col}, ST_GeomFromText(%s, %s))"
            )
            params = [wkt_geom, self.srid, wkt_geom, self.srid]

            if exclude_dnop:
                if isinstance(exclude_dnop, list):
                    placeholders = ", ".join(["%s"] * len(exclude_dnop))
                    sql += f" AND {self.pk} NOT IN ({placeholders})"
                    params.extend(exclude_dnop)
                else:
                    sql += f" AND {self.pk} != %s"
                    params.append(exclude_dnop)

            cur.execute(sql, params)
            overlapping = [row[0] for row in cur.fetchall()]
            return len(overlapping) == 0, overlapping
        except Exception as e:
            self._show_error(f"Gagal memeriksa topologi: {e}")
            return False, []
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  Get attribute columns (non-geometry, non-pk)
    # ------------------------------------------------------------------
    def get_attribute_columns(self, conn=None):
        """Return list of column names excluding geometry and PK."""
        should_close = False
        if conn is None:
            conn = self._get_conn()
            should_close = True
        if not conn:
            return []

        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = %s AND table_name = %s "
                "AND column_name NOT IN (%s, %s) "
                "ORDER BY ordinal_position",
                (self.schema, self.table, self.geom_col, self.pk)
            )
            return [row[0] for row in cur.fetchall()]
        except Exception as e:
            self._show_error(f"Gagal membaca kolom: {e}")
            return []
        finally:
            if should_close:
                conn.close()

    # ------------------------------------------------------------------
    #  CREATE POLYGON
    # ------------------------------------------------------------------
    def create_polygon(self, dnop, wkt_geom, attributes=None, username=None):
        """
        Insert a new polygon into the base table.
        attributes: dict of {column_name: value}
        """
        # Validate topology first
        is_valid, conflicts = self.validate_topology(wkt_geom)
        if not is_valid:
            self._show_error(
                f"Polygon baru overlap dengan bidang: {', '.join(str(c) for c in conflicts)}.\n"
                "Pastikan polygon tidak tumpang tindih."
            )
            return False

        conn = self._get_conn()
        if not conn:
            return False

        try:
            cur = conn.cursor()
            cols = [self.pk, self.geom_col]
            vals = [dnop, f"ST_GeomFromText('{wkt_geom}', {self.srid})"]
            params = []

            if attributes:
                for col, val in attributes.items():
                    cols.append(f'"{col}"')
                    vals.append("%s")
                    params.append(val)

            col_str = ", ".join(cols)
            # Build value string: PK and geom are literal SQL, rest are parameterized
            val_parts = ["%s", f"ST_GeomFromText(%s, {self.srid})"]
            param_list = [dnop, wkt_geom]
            if attributes:
                for col, val in attributes.items():
                    val_parts.append("%s")
                    param_list.append(val)
                    cols.append(f'"{col}"')

            # Rebuild cols properly
            cols = [self.pk, self.geom_col]
            if attributes:
                cols.extend(f'"{col}"' for col in attributes.keys())

            col_str = ", ".join(cols)
            val_str = ", ".join(val_parts)

            sql = f"INSERT INTO {self.fq_table} ({col_str}) VALUES ({val_str})"
            cur.execute(sql, param_list)
            conn.commit()

            if username:
                activity_logger.log_activity(
                    "POLYGON_CREATED", username,
                    f"Created polygon with {self.pk}={dnop}"
                )

            self._show_info(f"Polygon dengan {self.pk}={dnop} berhasil dibuat.")
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal membuat polygon: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  DELETE POLYGON
    # ------------------------------------------------------------------
    def delete_polygon(self, dnop, username=None):
        """Delete a polygon from the base table by primary key."""
        conn = self._get_conn()
        if not conn:
            return False

        try:
            cur = conn.cursor()
            cur.execute(
                f"DELETE FROM {self.fq_table} WHERE {self.pk} = %s",
                (dnop,)
            )
            if cur.rowcount == 0:
                self._show_error(f"Tidak ditemukan polygon dengan {self.pk}={dnop}.")
                conn.rollback()
                return False

            conn.commit()
            if username:
                activity_logger.log_activity(
                    "POLYGON_DELETED", username,
                    f"Deleted polygon {self.pk}={dnop}"
                )
            self._show_info(f"Polygon {self.pk}={dnop} berhasil dihapus.")
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal menghapus polygon: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  UPDATE GEOMETRY (for vertex editing)
    # ------------------------------------------------------------------
    def update_geometry(self, dnop, wkt_geom, username=None):
        """Update the geometry of an existing polygon."""
        is_valid, conflicts = self.validate_topology(wkt_geom, exclude_dnop=dnop)
        if not is_valid:
            self._show_error(
                f"Geometri baru overlap dengan bidang: {', '.join(str(c) for c in conflicts)}."
            )
            return False

        conn = self._get_conn()
        if not conn:
            return False

        try:
            cur = conn.cursor()
            cur.execute(
                f"UPDATE {self.fq_table} SET {self.geom_col} = ST_GeomFromText(%s, %s) "
                f"WHERE {self.pk} = %s",
                (wkt_geom, self.srid, dnop)
            )
            if cur.rowcount == 0:
                self._show_error(f"Tidak ditemukan polygon dengan {self.pk}={dnop}.")
                conn.rollback()
                return False

            conn.commit()
            if username:
                activity_logger.log_activity(
                    "GEOMETRY_UPDATED", username,
                    f"Updated geometry of {self.pk}={dnop}"
                )
            self._show_info(f"Geometri {self.pk}={dnop} berhasil diperbarui.")
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal memperbarui geometri: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  SPLIT POLYGON
    # ------------------------------------------------------------------
    def split_polygon(self, dnop, split_line_wkt, new_dnops, username=None):
        """
        Split a polygon using a line.
        new_dnops: list of DNOP values for the resulting parts.
        Returns True on success.
        """
        conn = self._get_conn()
        if not conn:
            return False

        try:
            cur = conn.cursor()

            # 1. Get the split result
            cur.execute(
                f"SELECT ST_AsText((ST_Dump(ST_Split("
                f"  {self.geom_col}, ST_GeomFromText(%s, %s)"
                f"))).geom) AS part_geom "
                f"FROM {self.fq_table} WHERE {self.pk} = %s",
                (split_line_wkt, self.srid, dnop)
            )
            parts = [row[0] for row in cur.fetchall()]

            if len(parts) < 2:
                self._show_error(
                    "Split gagal: garis pemotong tidak membelah polygon menjadi 2+ bagian. "
                    "Pastikan garis melewati polygon dari sisi ke sisi."
                )
                conn.rollback()
                return False

            if len(new_dnops) != len(parts):
                self._show_error(
                    f"Jumlah DNOP baru ({len(new_dnops)}) tidak sesuai "
                    f"dengan jumlah bagian hasil split ({len(parts)})."
                )
                conn.rollback()
                return False

            # 2. Get original attributes (minus geom and pk)
            attr_cols = self.get_attribute_columns(conn)
            if attr_cols:
                col_list = ", ".join(f'"{c}"' for c in attr_cols)
                cur.execute(
                    f"SELECT {col_list} FROM {self.fq_table} WHERE {self.pk} = %s",
                    (dnop,)
                )
                orig_attrs = cur.fetchone()
            else:
                orig_attrs = None

            # 3. Delete original polygon
            cur.execute(
                f"DELETE FROM {self.fq_table} WHERE {self.pk} = %s",
                (dnop,)
            )

            # 4. Insert new parts with original attributes
            for i, (part_wkt, new_dnop) in enumerate(zip(parts, new_dnops)):
                insert_cols = [self.pk, self.geom_col]
                insert_vals = ["%s", f"ST_GeomFromText(%s, {self.srid})"]
                insert_params = [new_dnop, part_wkt]

                if attr_cols and orig_attrs:
                    for j, col in enumerate(attr_cols):
                        insert_cols.append(f'"{col}"')
                        insert_vals.append("%s")
                        insert_params.append(orig_attrs[j])

                sql = (
                    f"INSERT INTO {self.fq_table} ({', '.join(insert_cols)}) "
                    f"VALUES ({', '.join(insert_vals)})"
                )
                cur.execute(sql, insert_params)

            conn.commit()
            if username:
                activity_logger.log_activity(
                    "POLYGON_SPLIT", username,
                    f"Split {self.pk}={dnop} into {new_dnops}"
                )
            self._show_info(
                f"Split berhasil: {self.pk}={dnop} → {', '.join(str(d) for d in new_dnops)}"
            )
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal split polygon: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  MERGE POLYGONS
    # ------------------------------------------------------------------
    def merge_polygons(self, dnop_list, keep_dnop, username=None):
        """
        Merge multiple polygons into one.
        keep_dnop: the DNOP whose attributes will be preserved.
        """
        if len(dnop_list) < 2:
            self._show_error("Pilih minimal 2 polygon untuk merge.")
            return False

        if keep_dnop not in dnop_list:
            self._show_error(f"DNOP '{keep_dnop}' tidak ada di daftar polygon yang dipilih.")
            return False

        conn = self._get_conn()
        if not conn:
            return False

        try:
            cur = conn.cursor()

            # 1. Compute merged geometry
            placeholders = ", ".join(["%s"] * len(dnop_list))
            cur.execute(
                f"SELECT ST_AsText(ST_Union({self.geom_col})) "
                f"FROM {self.fq_table} WHERE {self.pk} IN ({placeholders})",
                dnop_list
            )
            merged_wkt = cur.fetchone()[0]

            if not merged_wkt:
                self._show_error("Merge gagal: tidak ada geometri yang ditemukan.")
                conn.rollback()
                return False

            # 2. Update the kept polygon with merged geometry
            cur.execute(
                f"UPDATE {self.fq_table} SET {self.geom_col} = ST_GeomFromText(%s, %s) "
                f"WHERE {self.pk} = %s",
                (merged_wkt, self.srid, keep_dnop)
            )

            # 3. Delete the other polygons
            others = [d for d in dnop_list if d != keep_dnop]
            if others:
                placeholders = ", ".join(["%s"] * len(others))
                cur.execute(
                    f"DELETE FROM {self.fq_table} WHERE {self.pk} IN ({placeholders})",
                    others
                )

            conn.commit()
            if username:
                activity_logger.log_activity(
                    "POLYGON_MERGED", username,
                    f"Merged {dnop_list} into {self.pk}={keep_dnop}"
                )
            self._show_info(
                f"Merge berhasil: {', '.join(str(d) for d in dnop_list)} → {self.pk}={keep_dnop}"
            )
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal merge polygon: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  SWAP ATTRIBUTES
    # ------------------------------------------------------------------
    def swap_attributes(self, dnop_a, dnop_b, username=None):
        """
        Swap all non-geometry, non-PK attributes between two features.
        Geometry stays in place; only attribute values are exchanged.
        """
        conn = self._get_conn()
        if not conn:
            return False

        try:
            cur = conn.cursor()
            attr_cols = self.get_attribute_columns(conn)

            if not attr_cols:
                self._show_error("Tidak ada kolom atribut yang bisa ditukar.")
                conn.rollback()
                return False

            col_list = ", ".join(f'"{c}"' for c in attr_cols)

            # 1. Fetch attributes of both records
            cur.execute(
                f"SELECT {col_list} FROM {self.fq_table} WHERE {self.pk} = %s",
                (dnop_a,)
            )
            attrs_a = cur.fetchone()

            cur.execute(
                f"SELECT {col_list} FROM {self.fq_table} WHERE {self.pk} = %s",
                (dnop_b,)
            )
            attrs_b = cur.fetchone()

            if not attrs_a or not attrs_b:
                self._show_error("Salah satu atau kedua fitur tidak ditemukan.")
                conn.rollback()
                return False

            # 2. Update A with B's attributes
            set_clause = ", ".join(f'"{c}" = %s' for c in attr_cols)
            cur.execute(
                f"UPDATE {self.fq_table} SET {set_clause} WHERE {self.pk} = %s",
                list(attrs_b) + [dnop_a]
            )

            # 3. Update B with A's attributes
            cur.execute(
                f"UPDATE {self.fq_table} SET {set_clause} WHERE {self.pk} = %s",
                list(attrs_a) + [dnop_b]
            )

            conn.commit()
            if username:
                activity_logger.log_activity(
                    "ATTRIBUTES_SWAPPED", username,
                    f"Swapped attributes between {self.pk}={dnop_a} and {self.pk}={dnop_b}"
                )
            self._show_info(
                f"Atribut antara {self.pk}={dnop_a} dan {self.pk}={dnop_b} berhasil ditukar."
            )
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal menukar atribut: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  SAVE EDITING (commit vertex edits from QGIS buffer to DB)
    # ------------------------------------------------------------------
    def save_vertex_edits(self, layer, username=None):
        """
        Read modified geometries from a QGIS layer editing buffer
        and write them to the base table. Then commit and clear the buffer.
        """
        if not layer or not layer.isEditable():
            self._show_error("Layer tidak dalam mode edit.")
            return False

        # Get the edit buffer
        edit_buffer = layer.editBuffer()
        if not edit_buffer:
            self._show_info("Tidak ada perubahan untuk disimpan.")
            return True

        changed_geoms = edit_buffer.changedGeometries()
        if not changed_geoms:
            self._show_info("Tidak ada perubahan geometri untuk disimpan.")
            return True

        conn = self._get_conn()
        if not conn:
            return False

        pk_idx = layer.fields().indexFromName(self.pk)
        errors = []

        try:
            cur = conn.cursor()

            for fid, new_geom in changed_geoms.items():
                feature = layer.getFeature(fid)
                dnop = feature[self.pk]
                wkt = new_geom.asWkt()

                # Validate topology
                is_valid, conflicts = self.validate_topology(wkt, exclude_dnop=dnop)
                if not is_valid:
                    errors.append(
                        f"{self.pk}={dnop} overlap dengan: {', '.join(str(c) for c in conflicts)}"
                    )
                    continue

                cur.execute(
                    f"UPDATE {self.fq_table} SET {self.geom_col} = ST_GeomFromText(%s, %s) "
                    f"WHERE {self.pk} = %s",
                    (wkt, self.srid, dnop)
                )

            if errors:
                conn.rollback()
                self._show_error(
                    "Beberapa geometri gagal karena overlap:\n" + "\n".join(errors)
                )
                return False

            conn.commit()

            # Rollback the QGIS buffer (we already saved to DB)
            layer.rollBack()

            if username:
                activity_logger.log_activity(
                    "VERTEX_EDITS_SAVED", username,
                    f"Saved {len(changed_geoms)} geometry edits on layer: {layer.name()}"
                )
            self._show_info(
                f"{len(changed_geoms)} perubahan geometri berhasil disimpan ke database."
            )
            return True
        except Exception as e:
            conn.rollback()
            self._show_error(f"Gagal menyimpan perubahan geometri: {e}")
            return False
        finally:
            conn.close()

    # ------------------------------------------------------------------
    #  REFRESH LAYER & GEOSERVER CACHE
    # ------------------------------------------------------------------
    def refresh_layer_and_cache(self, layer):
        """Reload the QGIS layer data source and clear GeoServer cache."""
        if layer:
            layer.reload()
            layer.triggerRepaint()
        self.iface.mapCanvas().refreshAllLayers()
        clear_geoserver_cache(self.config_manager, self.iface.mainWindow())

    # ------------------------------------------------------------------
    #  UI helpers
    # ------------------------------------------------------------------
    def _show_error(self, msg):
        self.iface.messageBar().pushMessage(
            "Error Editing", msg, level=Qgis.Critical, duration=5
        )

    def _show_info(self, msg):
        self.iface.messageBar().pushMessage(
            "Editing", msg, level=Qgis.Success, duration=3
        )

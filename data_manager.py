"""
=========================================================
PETFOOD ANALYTICS
data_manager.py

Carga y administración de los datos del Excel.
=========================================================
"""

import os
import pandas as pd


class DataManager:

    def __init__(self):

        self.file_name = "BASE DATOS HERRAMIENTAS.xlsx"

        self.df = None

        self.load_data()

    # =====================================================
    # CARGAR EXCEL
    # =====================================================

    def load_data(self):

        if not os.path.exists(self.file_name):

            raise FileNotFoundError(
                f"No se encontró el archivo '{self.file_name}'."
            )

        self.df = pd.read_excel(
    self.file_name,
    engine="openpyxl"
)

        # Limpiar nombres de columnas
        self.df.columns = self.df.columns.str.strip()

    # =====================================================
    # DEVOLVER DATAFRAME
    # =====================================================

    def get_data(self):

        return self.df.copy()

    # =====================================================
    # FILTROS
    # =====================================================

    def get_years(self):

        years = sorted(self.df["AÑO"].dropna().unique())

        return ["Todos"] + [str(x) for x in years]

    def get_zones(self):

        zones = sorted(self.df["ZONAS"].dropna().unique())

        return ["Todas"] + list(zones)

    def get_pet_types(self):

        pets = sorted(self.df["TIPO MASCOTA"].dropna().unique())

        return ["Todas"] + list(pets)
    
    def get_cities(self):

        cities = sorted(self.df["CIUDAD"].dropna().unique())

        return ["Todas"] + list(cities)
    
    def get_brands(self):

        brands = sorted(
            self.df["MARCA"].dropna().unique()
        )

        return ["Todas"] + list(brands)

    # =====================================================
    # KPIs
    # =====================================================

    def total_sales(self):

        return self.df["VENTA SOLES"].sum()

    def total_kilos(self):

        return self.df["VENTA KILOS"].sum()

    def total_units(self):

        return self.df["VENTA UNIDADES"].sum()

    # =====================================================
    # FILTRAR DATA
    # =====================================================

    def filter_data(
        self,
        year="Todos",
        zone="Todas",
        pet="Todas"
    ):

        data = self.df.copy()

        if year != "Todos":

            data = data[data["AÑO"] == int(year)]

        if zone != "Todas":

            data = data[data["ZONAS"] == zone]

        if pet != "Todas":

            data = data[data["TIPO MASCOTA"] == pet]

        return data
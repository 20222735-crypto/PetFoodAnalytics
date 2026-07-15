"""
=========================================================
PETFOOD ANALYTICS
overview.py

Vista: Dashboard general
=========================================================
"""

import customtkinter as ctk

from styles import Colors, Fonts
from data_manager import DataManager
from charts import ChartManager


class Overview(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color=Colors.BACKGROUND)

        self.data = DataManager()
        self.chart = ChartManager()
        self._loaded = False

        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_filters()
        self.create_kpis()
        self.create_charts_area()
        self.load_filters()
        self.update_view()

    def create_header(self):
        header = ctk.CTkFrame(self, fg_color=Colors.CARD, height=70, corner_radius=12)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header.grid_propagate(False)

        ctk.CTkLabel(
            header,
            text="Dashboard General",
            font=Fonts.TITLE,
            text_color=Colors.TEXT,
        ).pack(anchor="w", padx=20, pady=18)

    def create_filters(self):
        self.filters = ctk.CTkFrame(self, fg_color=Colors.CARD, corner_radius=12)
        self.filters.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        self.filters.grid_columnconfigure((0, 1, 2), weight=1)

        labels = ["Año", "Zona", "Tipo Mascota"]
        for column, text in enumerate(labels):
            ctk.CTkLabel(
                self.filters,
                text=text,
                font=Fonts.NORMAL,
                text_color=Colors.TEXT,
            ).grid(row=0, column=column, padx=15, pady=(15, 5), sticky="w")

        self.cmb_year = ctk.CTkComboBox(self.filters, command=self.filters_changed)
        self.cmb_zone = ctk.CTkComboBox(self.filters, command=self.filters_changed)
        self.cmb_pet = ctk.CTkComboBox(self.filters, command=self.filters_changed)

        self.cmb_year.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")
        self.cmb_zone.grid(row=1, column=1, padx=15, pady=(0, 15), sticky="ew")
        self.cmb_pet.grid(row=1, column=2, padx=15, pady=(0, 15), sticky="ew")

    def create_kpis(self):
        self.kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        self.kpi_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.lbl_sales = self.create_card("Venta Total (S/)", 0)
        self.lbl_kilos = self.create_card("Venta Total (Kg)", 1)
        self.lbl_units = self.create_card("Venta Total (Unidades)", 2)

    def create_card(self, title, column):
        card = ctk.CTkFrame(self.kpi_frame, fg_color=Colors.CARD, corner_radius=12, height=105)
        card.grid(row=0, column=column, padx=8, sticky="nsew")
        card.grid_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=Fonts.CARD_TITLE,
            text_color=Colors.TEXT_LIGHT,
        ).pack(anchor="w", padx=20, pady=(15, 5))

        value = ctk.CTkLabel(card, text="0", font=Fonts.KPI, text_color=Colors.TEXT)
        value.pack(anchor="w", padx=20, pady=(0, 12))
        return value

    def create_charts_area(self):
        self.charts = ctk.CTkFrame(self, fg_color="transparent")
        self.charts.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.charts.grid_rowconfigure((0, 1), weight=1)
        self.charts.grid_columnconfigure((0, 1), weight=1)

        self.graph1 = self.create_chart_card("Ventas mensuales", 0, 0)
        self.graph2 = self.create_chart_card("Top marcas", 0, 1)
        self.graph3 = self.create_chart_card("Top fabricantes", 1, 0)
        self.graph4 = self.create_chart_card("Participación por mascota", 1, 1)

    def create_chart_card(self, title, row, column):
        card = ctk.CTkFrame(self.charts, fg_color=Colors.CARD, corner_radius=12)
        card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            font=Fonts.SUBTITLE,
            text_color=Colors.TEXT,
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(12, 0))

        body = ctk.CTkFrame(card, fg_color=Colors.CARD)
        body.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        return body

    def load_filters(self):
        self.cmb_year.configure(values=self.data.get_years())
        self.cmb_zone.configure(values=self.data.get_zones())
        self.cmb_pet.configure(values=self.data.get_pet_types())
        self.cmb_year.set("Todos")
        self.cmb_zone.set("Todas")
        self.cmb_pet.set("Todas")

    def filters_changed(self, _value=None):
        self.update_view()

    def update_view(self):
        df = self.data.filter_data(
            year=self.cmb_year.get(),
            zone=self.cmb_zone.get(),
            pet=self.cmb_pet.get(),
        )

        ventas = df["VENTA SOLES"].sum() if "VENTA SOLES" in df.columns else 0
        kilos = df["VENTA KILOS"].sum() if "VENTA KILOS" in df.columns else 0
        unidades = df["VENTA UNIDADES"].sum() if "VENTA UNIDADES" in df.columns else 0

        self.lbl_sales.configure(text=f"S/ {ventas:,.2f}")
        self.lbl_kilos.configure(text=f"{kilos:,.2f}")
        self.lbl_units.configure(text=f"{unidades:,.0f}")

        self.chart.monthly_sales(self.graph1, df)
        self.chart.top_brands(self.graph2, df)
        self.chart.top_manufacturers(self.graph3, df)
        self.chart.pet_type(self.graph4, df)

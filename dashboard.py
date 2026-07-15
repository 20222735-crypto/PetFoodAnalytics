"""
=========================================================
PETFOOD ANALYTICS
dashboard.py
=========================================================
"""

import customtkinter as ctk

from styles import Colors, Fonts, Sizes
from data_manager import DataManager
from charts import ChartManager
from export_utils import export_png, export_pdf

class Dashboard(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color=Colors.BACKGROUND)

        # -----------------------------
        # Datos
        # -----------------------------
        self.data = DataManager()
        self.chart = ChartManager()

        # -----------------------------
        # Layout principal
        # -----------------------------
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_main_area()

        # -----------------------------
        # Cargar información
        # -----------------------------
        self.load_filters()
        self.update_kpis()

    # =====================================================
    # SIDEBAR
    # =====================================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=Sizes.SIDEBAR_WIDTH,
            fg_color=Colors.SIDEBAR,
            corner_radius=0
        )

        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        self.logo = ctk.CTkLabel(
            self.sidebar,
            text="🐾 PetFood\nAnalytics",
            font=Fonts.TITLE,
            text_color="white",
            justify="center"
        )

        self.logo.pack(pady=(30, 40))

        self.btn_dashboard = ctk.CTkButton(
            self.sidebar,
            text="📊 Dashboard",
            height=45,
            font=Fonts.BUTTON,
            fg_color=Colors.PRIMARY
        )

        self.btn_dashboard.pack(fill="x", padx=20, pady=8)
    # =====================================================
    # EXPORTAR VISTA ACTUAL
    # =====================================================

    def export_current_png(self):

        export_png(

            self,

            "Dashboard"

        )


    def export_current_pdf(self):

        export_pdf(

            self,

            "Dashboard"

        )

    # =====================================================
    # MAIN
    # =====================================================

    def create_main_area(self):

        self.main = ctk.CTkFrame(
            self,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.main.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.main.grid_rowconfigure(3, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_filters()
        self.create_kpis()
        self.create_charts_area()

    # =====================================================
    # HEADER
    # =====================================================

    def create_header(self):

        self.header = ctk.CTkFrame(
            self.main,
            height=70,
            fg_color=Colors.CARD
        )

        self.header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(20, 10)
        )

        self.header.grid_propagate(False)

        self.lbl_title = ctk.CTkLabel(
            self.header,
            text="Dashboard de Ventas de Alimentos para Mascotas",
            font=Fonts.TITLE
        )

        self.lbl_title.pack(
            side="left",
            padx=20,
            pady=15
        )
        buttons = ctk.CTkFrame(
            self.header,
            fg_color="transparent"
        )

        buttons.pack(
            side="right",
            padx=20
        )

        ctk.CTkButton(

            buttons,

            text="📄 Exportar PDF",

            width=140,

            command=self.export_current_pdf

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            buttons,

            text="🖼 Exportar PNG",

            width=140,

            command=self.export_current_png

        ).pack(

            side="left",

            padx=5

        )

    # =====================================================
    # FILTROS
    # =====================================================

    def create_filters(self):

        self.filters = ctk.CTkFrame(
            self.main,
            fg_color=Colors.CARD
        )

        self.filters.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=10
        )

        self.filters.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            self.filters,
            text="Año"
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        ctk.CTkLabel(
            self.filters,
            text="Zona"
        ).grid(row=0, column=1, padx=15, pady=(15, 5), sticky="w")

        ctk.CTkLabel(
            self.filters,
            text="Tipo Mascota"
        ).grid(row=0, column=2, padx=15, pady=(15, 5), sticky="w")

        self.cmb_year = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_year.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

        self.cmb_zone = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_zone.grid(row=1, column=1, padx=15, pady=(0, 15), sticky="ew")

        self.cmb_pet = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_pet.grid(row=1, column=2, padx=15, pady=(0, 15), sticky="ew")

    # =====================================================
    # KPIS
    # =====================================================

    def create_kpis(self):

        self.kpi_frame = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.kpi_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=10
        )

        self.kpi_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.lbl_sales = self.create_card(
            "Venta Total (S/)",
            0
        )

        self.lbl_kilos = self.create_card(
            "Venta Total (Kg)",
            1
        )

        self.lbl_units = self.create_card(
            "Venta Total (Unidades)",
            2
        )

    def create_card(self, title, column):

        frame = ctk.CTkFrame(
            self.kpi_frame,
            fg_color=Colors.CARD,
            height=110
        )

        frame.grid(
            row=0,
            column=column,
            padx=8,
            sticky="nsew"
        )

        frame.grid_propagate(False)

        ctk.CTkLabel(
            frame,
            text=title,
            font=Fonts.CARD_TITLE
        ).pack(anchor="w", padx=20, pady=(18, 5))

        value = ctk.CTkLabel(
            frame,
            text="0",
            font=Fonts.KPI
        )

        value.pack(anchor="w", padx=20)

        return value

    # =====================================================
    # CHARTS
    # =====================================================

    def create_charts_area(self):

        self.charts = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.charts.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 20)
        )

        self.charts.grid_rowconfigure((0, 1), weight=1)
        self.charts.grid_columnconfigure((0, 1), weight=1)

        # ===============================
        # Gráfico 1
        # ===============================

        self.graph1 = ctk.CTkFrame(
            self.charts,
            fg_color=Colors.CARD
        )

        self.graph1.grid(
            row=0,
            column=0,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        # ===============================
        # Gráfico 2
        # ===============================

        self.graph2 = ctk.CTkFrame(
            self.charts,
            fg_color=Colors.CARD
        )

        self.graph2.grid(
            row=0,
            column=1,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        # ===============================
        # Gráfico 3
        # ===============================

        self.graph3 = ctk.CTkFrame(
            self.charts,
            fg_color=Colors.CARD
        )

        self.graph3.grid(
            row=1,
            column=0,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        # ===============================
        # Gráfico 4
        # ===============================

        self.graph4 = ctk.CTkFrame(
            self.charts,
            fg_color=Colors.CARD
        )

        self.graph4.grid(
            row=1,
            column=1,
            padx=8,
            pady=8,
            sticky="nsew"
        )

    # =====================================================
    # CARGAR FILTROS
    # =====================================================

    def load_filters(self):

        self.cmb_year.configure(
            values=self.data.get_years()
        )

        self.cmb_zone.configure(
            values=self.data.get_zones()
        )

        self.cmb_pet.configure(
            values=self.data.get_pet_types()
        )

        self.cmb_year.set("Todos")
        self.cmb_zone.set("Todas")
        self.cmb_pet.set("Todas")

    # =====================================================
    # ACTUALIZAR KPI
    # =====================================================

    def update_kpis(self):

        df = self.data.filter_data(
            self.cmb_year.get(),
            self.cmb_zone.get(),
            self.cmb_pet.get()
        )

        ventas = df["VENTA SOLES"].sum()
        kilos = df["VENTA KILOS"].sum()
        unidades = df["VENTA UNIDADES"].sum()

        self.lbl_sales.configure(
            text=f"S/ {ventas:,.2f}"
        )

        self.lbl_kilos.configure(
            text=f"{kilos:,.2f}"
        )

        self.lbl_units.configure(
            text=f"{unidades:,.0f}"
        )
        self.update_charts(df)

    # =====================================================
    # EVENTO FILTROS
    # =====================================================

    def filters_changed(self, value):

        self.update_kpis()
    
    # =====================================================
    # ACTUALIZAR GRÁFICOS
    # =====================================================

    def update_charts(self, df):

        self.chart.monthly_sales(
            self.graph1,
            df
        )

        self.chart.top_brands(
            self.graph2,
            df
        )

        self.chart.top_manufacturers(
            self.graph3,
            df
        )

        self.chart.pet_type(
            self.graph4,
            df
        )
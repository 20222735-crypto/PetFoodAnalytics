"""
=========================================================
PETFOOD ANALYTICS
Módulo: Análisis de Ventas
Archivo: sales.py
=========================================================
"""

import customtkinter as ctk
import pandas as pd

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from styles import Colors, Fonts
from data_manager import DataManager
from export_utils import export_png, export_pdf

class Sales(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master)

        self.configure(
            fg_color=Colors.BACKGROUND
        )

        # =================================================
        # DATOS
        # =================================================

        self.data = DataManager()
        self.df_base = self.data.get_data()

        self.prepare_data()

        # =================================================
        # LAYOUT PRINCIPAL
        # =================================================

        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_filters()
        self.create_kpis()
        self.create_charts_area()

        self.load_filters()
        self.update_view()

    # =====================================================
    # PREPARAR DATOS
    # =====================================================

    def prepare_data(self):

        text_columns = [
            "ZONAS",
            "CIUDAD",
            "MARCA",
            "FABRICANTE",
            "TIPO TIENDA",
            "SKU",
            "SUB CATEGORIA"
        ]

        numeric_columns = [
            "AÑO",
            "VENTA SOLES",
            "VENTA KILOS",
            "VENTA UNIDADES"
        ]

        for column in text_columns:

            if column in self.df_base.columns:

                self.df_base[column] = (
                    self.df_base[column]
                    .fillna("SIN DATO")
                    .astype(str)
                    .str.strip()
                )

        for column in numeric_columns:

            if column in self.df_base.columns:

                self.df_base[column] = pd.to_numeric(
                    self.df_base[column],
                    errors="coerce"
                )

    # =====================================================
    # HEADER
    # =====================================================

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            height=70,
            corner_radius=12
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(20, 10)
        )

        header.grid_propagate(False)

        ctk.CTkLabel(
            header,
            text="Análisis de Ventas",
            font=Fonts.TITLE,
            text_color=Colors.TEXT
        ).pack(
            anchor="w",
            padx=20,
            pady=18
        )

    # =====================================================
    # FILTROS
    # =====================================================

    def create_filters(self):

        self.filters = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            corner_radius=12
        )

        self.filters.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=10
        )

        self.filters.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        labels = [
            "Año",
            "Zona",
            "Ciudad",
            "Marca"
        ]

        for column, text in enumerate(labels):

            ctk.CTkLabel(
                self.filters,
                text=text,
                font=Fonts.NORMAL,
                text_color=Colors.TEXT
            ).grid(
                row=0,
                column=column,
                padx=15,
                pady=(15, 5),
                sticky="w"
            )

        self.cmb_year = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_zone = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_city = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_brand = ctk.CTkComboBox(
            self.filters,
            command=self.filters_changed
        )

        self.cmb_year.grid(
            row=1,
            column=0,
            padx=15,
            pady=(0, 15),
            sticky="ew"
        )

        self.cmb_zone.grid(
            row=1,
            column=1,
            padx=15,
            pady=(0, 15),
            sticky="ew"
        )

        self.cmb_city.grid(
            row=1,
            column=2,
            padx=15,
            pady=(0, 15),
            sticky="ew"
        )

        self.cmb_brand.grid(
            row=1,
            column=3,
            padx=15,
            pady=(0, 15),
            sticky="ew"
        )

    # =====================================================
    # KPIs
    # =====================================================

    def create_kpis(self):

        self.kpi_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.kpi_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=10
        )

        self.kpi_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        self.lbl_sales = self.create_card(
            "Venta Total (S/.)",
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

        self.lbl_avg = self.create_card(
            "Venta Promedio por Registro",
            3
        )

    def create_card(self, title, column):

        card = ctk.CTkFrame(
            self.kpi_frame,
            fg_color=Colors.CARD,
            corner_radius=12
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=Fonts.CARD_TITLE,
            text_color=Colors.TEXT_LIGHT
        ).pack(
            anchor="w",
            padx=20,
            pady=(15, 5)
        )

        value = ctk.CTkLabel(
            card,
            text="0",
            font=Fonts.KPI,
            text_color=Colors.TEXT
        )

        value.pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        return value

    # =====================================================
    # ÁREA DE GRÁFICOS
    # =====================================================

    def create_charts_area(self):

        self.charts = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )

        self.charts.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 20)
        )

        self.charts.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        self.chart_brand = self.create_chart_card(
            "Top 10 Marcas",
            0,
            0
        )

        self.chart_manufacturer = self.create_chart_card(
            "Top Fabricantes",
            0,
            1
        )

        self.chart_city = self.create_chart_card(
            "Ventas por Ciudad",
            1,
            0
        )

        self.chart_store = self.create_chart_card(
            "Ventas por Tipo de Tienda",
            1,
            1
        )

        self.chart_sku = self.create_chart_card(
            "Top SKU",
            2,
            0
        )

        self.chart_category = self.create_chart_card(
            "Ventas por Subcategoría",
            2,
            1
        )

    def create_chart_card(
        self,
        title,
        row,
        column
    ):

        card = ctk.CTkFrame(
            self.charts,
            fg_color=Colors.CARD,
            corner_radius=12,
            height=350
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        card.grid_propagate(False)
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            font=Fonts.SUBTITLE,
            text_color=Colors.TEXT
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(15, 5)
        )

        content = ctk.CTkFrame(
            card,
            fg_color=Colors.CARD,
            corner_radius=0
        )

        content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(0, 10)
        )

        return content

    # =====================================================
    # CARGAR FILTROS
    # =====================================================

    def load_filters(self):

        years = []

        if "AÑO" in self.df_base.columns:

            years = (
                self.df_base["AÑO"]
                .dropna()
                .astype(int)
                .astype(str)
                .unique()
                .tolist()
            )

            years = sorted(years)

        zones = self.get_unique_values(
            "ZONAS"
        )

        cities = self.get_unique_values(
            "CIUDAD"
        )

        brands = self.get_unique_values(
            "MARCA"
        )

        self.cmb_year.configure(
            values=["Todos"] + years
        )

        self.cmb_zone.configure(
            values=["Todas"] + zones
        )

        self.cmb_city.configure(
            values=["Todas"] + cities
        )

        self.cmb_brand.configure(
            values=["Todas"] + brands
        )

        self.cmb_year.set("Todos")
        self.cmb_zone.set("Todas")
        self.cmb_city.set("Todas")
        self.cmb_brand.set("Todas")

    def get_unique_values(self, column):

        if column not in self.df_base.columns:

            return []

        values = (
            self.df_base[column]
            .dropna()
            .astype(str)
            .str.strip()
        )

        values = values[
            values != ""
        ]

        return sorted(
            values.unique().tolist()
        )

    # =====================================================
    # OBTENER DATA FILTRADA
    # =====================================================

    def get_filtered_data(self):

        df = self.df_base

        selected_year = self.cmb_year.get()
        selected_zone = self.cmb_zone.get()
        selected_city = self.cmb_city.get()
        selected_brand = self.cmb_brand.get()

        if selected_year != "Todos":

            df = df[
                df["AÑO"] == int(selected_year)
            ]

        if selected_zone != "Todas":

            df = df[
                df["ZONAS"] == selected_zone
            ]

        if selected_city != "Todas":

            df = df[
                df["CIUDAD"] == selected_city
            ]

        if selected_brand != "Todas":

            df = df[
                df["MARCA"] == selected_brand
            ]

        return df.copy()

    # =====================================================
    # ACTUALIZAR VISTA
    # =====================================================

    def update_view(self):

        df = self.get_filtered_data()

        self.update_kpis(df)
        self.update_charts(df)

    # =====================================================
    # ACTUALIZAR KPIs
    # =====================================================

    def update_kpis(self, df):

        total_sales = self.get_numeric_sum(
            df,
            "VENTA SOLES"
        )

        total_kilos = self.get_numeric_sum(
            df,
            "VENTA KILOS"
        )

        total_units = self.get_numeric_sum(
            df,
            "VENTA UNIDADES"
        )

        if len(df) > 0:

            average_sale = (
                total_sales / len(df)
            )

        else:

            average_sale = 0

        self.lbl_sales.configure(
            text=f"S/ {total_sales:,.2f}"
        )

        self.lbl_kilos.configure(
            text=f"{total_kilos:,.2f}"
        )

        self.lbl_units.configure(
            text=f"{total_units:,.0f}"
        )

        self.lbl_avg.configure(
            text=f"S/ {average_sale:,.2f}"
        )

    @staticmethod
    def get_numeric_sum(df, column):

        if column not in df.columns:

            return 0

        return (
            pd.to_numeric(
                df[column],
                errors="coerce"
            )
            .fillna(0)
            .sum()
        )

    # =====================================================
    # ACTUALIZAR GRÁFICOS
    # =====================================================

    def update_charts(self, df):

        self.draw_horizontal_chart(
            self.chart_brand,
            df,
            "MARCA",
            10
        )

        self.draw_horizontal_chart(
            self.chart_manufacturer,
            df,
            "FABRICANTE",
            8
        )

        self.draw_horizontal_chart(
            self.chart_city,
            df,
            "CIUDAD",
            10
        )

        self.draw_horizontal_chart(
            self.chart_store,
            df,
            "TIPO TIENDA",
            10
        )

        self.draw_horizontal_chart(
            self.chart_sku,
            df,
            "SKU",
            10
        )

        self.draw_horizontal_chart(
            self.chart_category,
            df,
            "SUB CATEGORIA",
            10
        )

    def draw_horizontal_chart(
        self,
        frame,
        df,
        category,
        limit
    ):

        self.clear_frame(frame)

        if (
            df.empty
            or category not in df.columns
            or "VENTA SOLES" not in df.columns
        ):

            self.show_no_data(frame)

            return

        data = df[
            [
                category,
                "VENTA SOLES"
            ]
        ].copy()

        data[category] = (
            data[category]
            .fillna("SIN DATO")
            .astype(str)
            .str.strip()
        )

        data["VENTA SOLES"] = pd.to_numeric(
            data["VENTA SOLES"],
            errors="coerce"
        ).fillna(0)

        grouped = (
            data.groupby(category)[
                "VENTA SOLES"
            ]
            .sum()
            .sort_values(
                ascending=False
            )
            .head(limit)
            .sort_values(
                ascending=True
            )
        )

        if grouped.empty:

            self.show_no_data(frame)

            return

        labels = [
            self.shorten_label(
                label,
                27
            )
            for label in grouped.index
        ]

        figure = Figure(
            figsize=(5.8, 2.7),
            dpi=100
        )

        axis = figure.add_subplot(111)

        axis.barh(
            labels,
            grouped.values
        )

        axis.tick_params(
            axis="both",
            labelsize=8
        )

        axis.grid(
            axis="x",
            alpha=0.25
        )

        axis.set_axisbelow(True)

        figure.tight_layout()

        canvas = FigureCanvasTkAgg(
            figure,
            master=frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        frame.chart_canvas = canvas

    # =====================================================
    # UTILIDADES DE GRÁFICOS
    # =====================================================

    @staticmethod
    def clear_frame(frame):

        for widget in frame.winfo_children():

            widget.destroy()

    @staticmethod
    def show_no_data(frame):

        ctk.CTkLabel(
            frame,
            text="No hay datos para mostrar",
            font=Fonts.NORMAL,
            text_color=Colors.TEXT_LIGHT
        ).pack(
            expand=True
        )

    @staticmethod
    def shorten_label(
        value,
        max_length
    ):

        text = str(value)

        if len(text) <= max_length:

            return text

        return (
            text[:max_length - 3]
            + "..."
        )

    # =====================================================
    # CAMBIO DE FILTROS
    # =====================================================

    def filters_changed(self, _value):

        self.update_view()


# =========================================================
# EJECUTAR SALES.PY DE FORMA INDEPENDIENTE
# =========================================================

def main():

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()

    app.title(
        "PetFood Analytics - Análisis de Ventas"
    )

    app.geometry(
        "1450x850"
    )

    app.minsize(
        1200,
        700
    )

    sales_view = Sales(app)

    sales_view.pack(
        fill="both",
        expand=True
    )

    app.mainloop()


if __name__ == "__main__":

    main()
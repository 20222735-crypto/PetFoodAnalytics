"""
=========================================================
PETFOOD ANALYTICS
charts.py

Funciones para generar gráficos con Matplotlib.
=========================================================
"""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ChartManager:

    def __init__(self):
        plt.style.use("ggplot")

    # =====================================================
    # LIMPIAR FRAME
    # =====================================================

    def clear_frame(self, frame):

        for widget in frame.winfo_children():
            widget.destroy()

    # =====================================================
    # TOP 10 MARCAS
    # =====================================================

    def top_brands(self, frame, df):

        self.clear_frame(frame)

        data = (
            df.groupby("MARCA")["VENTA SOLES"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        fig, ax = plt.subplots(figsize=(6,4))

        ax.barh(
            data.index[::-1],
            data.values[::-1]
        )

        ax.set_title("Top 10 Marcas")

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig,
            master=frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    # =====================================================
    # TOP FABRICANTES
    # =====================================================

    def top_manufacturers(self, frame, df):

        self.clear_frame(frame)

        data = (
            df.groupby("FABRICANTE")["VENTA SOLES"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        fig, ax = plt.subplots(figsize=(6,4))

        ax.bar(
            data.index,
            data.values
        )

        ax.set_title("Top 5 Fabricantes")

        plt.xticks(rotation=20)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig,
            master=frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    # =====================================================
    # TIPO MASCOTA
    # =====================================================

    def pet_type(self, frame, df):

        self.clear_frame(frame)

        data = (
            df.groupby("TIPO MASCOTA")["VENTA SOLES"]
            .sum()
        )

        fig, ax = plt.subplots(figsize=(5,4))

        ax.pie(
            data.values,
            labels=data.index,
            autopct="%1.1f%%"
        )

        ax.set_title("Participación por Mascota")

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig,
            master=frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    # =====================================================
    # EVOLUCIÓN MENSUAL
    # =====================================================

    def monthly_sales(self, frame, df):

        self.clear_frame(frame)

        data = (
            df.groupby(["MES_COD","MES"])["VENTA SOLES"]
            .sum()
            .reset_index()
            .sort_values("MES_COD")
        )

        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(
            data["MES"],
            data["VENTA SOLES"],
            linewidth=3,
            marker="o"
        )

        ax.set_title("Ventas Mensuales")

        plt.xticks(rotation=30)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig,
            master=frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )
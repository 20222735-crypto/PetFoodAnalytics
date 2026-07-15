"""
=========================================================
PETFOOD ANALYTICS
Módulo: Comparativas e Insights
Fase 4: indicadores ampliados, gráfico mejorado y lectura comercial
=========================================================
"""

import customtkinter as ctk
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from data_manager import DataManager
from styles import Colors, Fonts
from export_utils import export_png, export_pdf

class Insights(ctk.CTkFrame):
    """Compara marcas, fabricantes, años o zonas y genera insights."""

    COMPARACIONES = {
        "Marca vs. Marca": "MARCA",
        "Fabricante vs. Fabricante": "FABRICANTE",
        "Año vs. Año": "AÑO",
        "Zona vs. Zona": "ZONAS",
    }

    METRICAS = {
        "Venta en soles": "VENTA SOLES",
        "Venta en kilos": "VENTA KILOS",
        "Venta en unidades": "VENTA UNIDADES",
    }

    MESES_ORDEN = {
        "ENERO": 1,
        "FEBRERO": 2,
        "MARZO": 3,
        "ABRIL": 4,
        "MAYO": 5,
        "JUNIO": 6,
        "JULIO": 7,
        "AGOSTO": 8,
        "SEPTIEMBRE": 9,
        "OCTUBRE": 10,
        "NOVIEMBRE": 11,
        "DICIEMBRE": 12,
    }

    def __init__(self, master):
        super().__init__(master, fg_color=Colors.BACKGROUND)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # Se usa la misma base que emplean las demás pantallas.
        self.df = DataManager().get_data().copy()
        self.prepare_data()

        self.create_header()
        self.create_filters()
        self.create_results()
        self.create_analysis_area()

        self.load_period_filters()
        self.update_elements("Marca vs. Marca")
        self.after(150, self.compare)

    # =====================================================
    # PREPARACIÓN DE DATOS
    # =====================================================
    def prepare_data(self):
        """Normaliza los nombres y tipos de las columnas que vamos a usar."""

        self.df.columns = [str(column).strip().upper() for column in self.df.columns]

        required = {
            "AÑO",
            "MES",
            "ZONAS",
            "FABRICANTE",
            "MARCA",
            "VENTA KILOS",
            "VENTA SOLES",
            "VENTA UNIDADES",
        }
        missing = sorted(required.difference(self.df.columns))
        if missing:
            raise ValueError(
                "Faltan columnas necesarias en la base: " + ", ".join(missing)
            )

        self.df["AÑO"] = pd.to_numeric(self.df["AÑO"], errors="coerce")

        if "MES_COD" in self.df.columns:
            self.df["MES_COD"] = pd.to_numeric(
                self.df["MES_COD"], errors="coerce"
            )

        for column in ("VENTA SOLES", "VENTA KILOS", "VENTA UNIDADES"):
            self.df[column] = pd.to_numeric(
                self.df[column], errors="coerce"
            ).fillna(0)

        for column in ("MES", "ZONAS", "FABRICANTE", "MARCA"):
            self.df[column] = self.df[column].astype(str).str.strip()

    # =====================================================
    # INTERFAZ
    # =====================================================
    def create_header(self):
        header = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            height=70,
            corner_radius=12,
        )
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header.grid_propagate(False)

        ctk.CTkLabel(
            header,
            text="Comparativas e Insights",
            font=Fonts.TITLE,
            text_color=Colors.TEXT,
        ).pack(anchor="w", padx=20, pady=18)

    def create_filters(self):
        card = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            corner_radius=12,
        )
        card.grid(row=1, column=0, sticky="ew", padx=20, pady=10)

        for column in range(7):
            card.grid_columnconfigure(column, weight=1)

        labels = [
            "Tipo de comparación",
            "Año",
            "Mes",
            "Elemento A",
            "Elemento B",
            "Métrica",
        ]

        for column, text in enumerate(labels):
            ctk.CTkLabel(
                card,
                text=text,
                font=Fonts.NORMAL,
                text_color=Colors.TEXT,
            ).grid(row=0, column=column, padx=8, pady=(15, 5), sticky="w")

        self.cmb_comparison = ctk.CTkComboBox(
            card,
            values=list(self.COMPARACIONES.keys()),
            command=self.comparison_changed,
            state="readonly",
        )
        self.cmb_comparison.set("Marca vs. Marca")
        self.cmb_comparison.grid(
            row=1, column=0, padx=8, pady=(0, 15), sticky="ew"
        )

        self.cmb_year = ctk.CTkComboBox(
            card,
            values=["Todos"],
            command=self.filter_changed,
            state="readonly",
        )
        self.cmb_year.set("Todos")
        self.cmb_year.grid(row=1, column=1, padx=8, pady=(0, 15), sticky="ew")

        self.cmb_month = ctk.CTkComboBox(
            card,
            values=["Todos"],
            command=self.filter_changed,
            state="readonly",
        )
        self.cmb_month.set("Todos")
        self.cmb_month.grid(row=1, column=2, padx=8, pady=(0, 15), sticky="ew")

        self.cmb_a = ctk.CTkComboBox(card, values=["Cargando..."], state="readonly")
        self.cmb_a.grid(row=1, column=3, padx=8, pady=(0, 15), sticky="ew")

        self.cmb_b = ctk.CTkComboBox(card, values=["Cargando..."], state="readonly")
        self.cmb_b.grid(row=1, column=4, padx=8, pady=(0, 15), sticky="ew")

        self.cmb_metric = ctk.CTkComboBox(
            card,
            values=list(self.METRICAS.keys()),
            state="readonly",
        )
        self.cmb_metric.set("Venta en soles")
        self.cmb_metric.grid(row=1, column=5, padx=8, pady=(0, 15), sticky="ew")

        ctk.CTkButton(
            card,
            text="Comparar",
            font=Fonts.BUTTON,
            command=self.compare,
        ).grid(row=1, column=6, padx=8, pady=(0, 15), sticky="ew")

    def create_results(self):
        """Crea ocho tarjetas con los principales indicadores comparativos."""

        result_container = ctk.CTkFrame(self, fg_color="transparent")
        result_container.grid(row=2, column=0, sticky="ew", padx=20, pady=10)

        for column in range(4):
            result_container.grid_columnconfigure(column, weight=1)

        self.card_a, self.title_a, self.value_a = self.create_result_card(
            result_container, 0, 0, "Valor del elemento A"
        )
        self.card_b, self.title_b, self.value_b = self.create_result_card(
            result_container, 0, 1, "Valor del elemento B"
        )
        (
            self.card_difference,
            self.title_difference,
            self.value_difference,
        ) = self.create_result_card(
            result_container, 0, 2, "Diferencia absoluta"
        )
        (
            self.card_variation,
            self.title_variation,
            self.value_variation,
        ) = self.create_result_card(
            result_container, 0, 3, "Diferencia porcentual"
        )

        (
            self.card_share_a,
            self.title_share_a,
            self.value_share_a,
        ) = self.create_result_card(
            result_container, 1, 0, "Participación del elemento A"
        )
        (
            self.card_share_b,
            self.title_share_b,
            self.value_share_b,
        ) = self.create_result_card(
            result_container, 1, 1, "Participación del elemento B"
        )
        (
            self.card_price_a,
            self.title_price_a,
            self.value_price_a,
        ) = self.create_result_card(
            result_container, 1, 2, "Precio promedio de A"
        )
        (
            self.card_price_b,
            self.title_price_b,
            self.value_price_b,
        ) = self.create_result_card(
            result_container, 1, 3, "Precio promedio de B"
        )

    def create_result_card(self, parent, row, column, title):
        card = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=12,
        )
        card.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=Fonts.NORMAL,
            text_color=Colors.TEXT_LIGHT,
        )
        title_label.pack(anchor="w", padx=20, pady=(14, 4))

        value_label = ctk.CTkLabel(
            card,
            text="—",
            font=Fonts.SUBTITLE,
            text_color=Colors.TEXT,
        )
        value_label.pack(anchor="w", padx=20, pady=(0, 14))

        return card, title_label, value_label

    def create_analysis_area(self):
        """Crea el gráfico comparativo y el cuadro de hallazgos."""

        analysis = ctk.CTkFrame(self, fg_color="transparent")
        analysis.grid(row=4, column=0, sticky="nsew", padx=20, pady=(0, 20))
        analysis.grid_columnconfigure(0, weight=3)
        analysis.grid_columnconfigure(1, weight=2)
        analysis.grid_rowconfigure(0, weight=1)

        chart_card = ctk.CTkFrame(
            analysis,
            fg_color=Colors.CARD,
            corner_radius=12,
        )
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(6, 6), pady=6)

        ctk.CTkLabel(
            chart_card,
            text="Gráfico comparativo",
            font=Fonts.SUBTITLE,
            text_color=Colors.TEXT,
        ).pack(anchor="w", padx=20, pady=(14, 0))

        self.figure = Figure(figsize=(6.5, 2.7), dpi=100, facecolor="white")
        self.axis = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.17, right=0.96, top=0.86, bottom=0.22)

        self.chart_canvas = FigureCanvasTkAgg(self.figure, master=chart_card)
        self.chart_canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=12, pady=(2, 12)
        )

        insight_card = ctk.CTkFrame(
            analysis,
            fg_color=Colors.CARD,
            corner_radius=12,
        )
        insight_card.grid(row=0, column=1, sticky="nsew", padx=(6, 6), pady=6)

        ctk.CTkLabel(
            insight_card,
            text="Principales hallazgos",
            font=Fonts.SUBTITLE,
            text_color=Colors.TEXT,
        ).pack(anchor="w", padx=20, pady=(18, 8))

        self.lbl_insight = ctk.CTkLabel(
            insight_card,
            text="Selecciona dos elementos y presiona Comparar.",
            font=Fonts.NORMAL,
            text_color=Colors.TEXT_LIGHT,
            justify="left",
            anchor="nw",
            wraplength=390,
        )
        self.lbl_insight.pack(
            anchor="nw", fill="both", expand=True, padx=20, pady=(0, 18)
        )

    # =====================================================
    # FILTROS
    # =====================================================
    def load_period_filters(self):
        years = (
            pd.to_numeric(self.df["AÑO"], errors="coerce")
            .dropna()
            .astype(int)
            .sort_values()
            .unique()
            .astype(str)
            .tolist()
        )
        self.cmb_year.configure(values=["Todos"] + years)
        self.cmb_year.set("Todos")

        month_series = self.df[["MES"]].drop_duplicates().copy()
        month_series["MES"] = month_series["MES"].astype(str).str.strip()

        if "MES_COD" in self.df.columns:
            month_order = (
                self.df[["MES", "MES_COD"]]
                .dropna(subset=["MES"])
                .drop_duplicates(subset=["MES"])
                .sort_values("MES_COD")
            )
            months = month_order["MES"].astype(str).str.strip().tolist()
        else:
            months = sorted(
                month_series["MES"].tolist(),
                key=lambda month: self.MESES_ORDEN.get(month.upper(), 99),
            )

        months = [month for month in months if month and month.lower() != "nan"]
        self.cmb_month.configure(values=["Todos"] + months)
        self.cmb_month.set("Todos")

    def comparison_changed(self, selected_value):
        """Activa o desactiva el filtro de año según la comparación."""

        if selected_value == "Año vs. Año":
            self.cmb_year.set("Todos")
            self.cmb_year.configure(state="disabled")
        else:
            self.cmb_year.configure(state="readonly")

        self.update_elements(selected_value)

    def filter_changed(self, _selected_value=None):
        self.update_elements(self.cmb_comparison.get())

    def get_filtered_data(self):
        """Aplica los filtros de año y mes elegidos por el usuario."""

        filtered = self.df.copy()
        comparison = self.cmb_comparison.get()
        selected_year = self.cmb_year.get()
        selected_month = self.cmb_month.get()

        # En Año vs. Año necesitamos conservar varios años para compararlos.
        if comparison != "Año vs. Año" and selected_year != "Todos":
            filtered = filtered[filtered["AÑO"] == int(selected_year)]

        if selected_month != "Todos":
            filtered = filtered[filtered["MES"] == selected_month]

        return filtered

    def update_elements(self, comparison_selected):
        """Actualiza los elementos A y B según los filtros seleccionados."""

        column = self.COMPARACIONES[comparison_selected]
        filtered = self.get_filtered_data()

        if column == "AÑO":
            series = (
                pd.to_numeric(filtered[column], errors="coerce")
                .dropna()
                .astype(int)
            )
            values = sorted(series.unique().astype(str).tolist())
        else:
            series = filtered[column].dropna().astype(str).str.strip()
            values = sorted(
                [value for value in series.unique().tolist() if value and value != "nan"]
            )

        if not values:
            values = ["Sin datos"]

        current_a = self.cmb_a.get()
        current_b = self.cmb_b.get()

        self.cmb_a.configure(values=values)
        self.cmb_b.configure(values=values)

        # Mantiene la selección actual cuando sigue siendo válida.
        # En la primera carga, propone los dos elementos con mayor venta en soles.
        if current_a in values and current_b in values and current_a != current_b:
            default_a = current_a
            default_b = current_b
        elif values != ["Sin datos"]:
            if column == "AÑO":
                ranking = (
                    filtered.assign(
                        _AÑO_TEXTO=pd.to_numeric(
                            filtered["AÑO"], errors="coerce"
                        ).astype("Int64").astype(str)
                    )
                    .groupby("_AÑO_TEXTO", dropna=True)["VENTA SOLES"]
                    .sum()
                    .sort_values(ascending=False)
                )
            else:
                ranking = (
                    filtered.assign(
                        _ELEMENTO=filtered[column].astype(str).str.strip()
                    )
                    .groupby("_ELEMENTO", dropna=True)["VENTA SOLES"]
                    .sum()
                    .sort_values(ascending=False)
                )

            ranked_values = [
                str(value)
                for value in ranking.index.tolist()
                if str(value) in values
            ]
            default_a = ranked_values[0] if ranked_values else values[0]
            default_b = (
                ranked_values[1]
                if len(ranked_values) > 1
                else (values[1] if len(values) > 1 else values[0])
            )
        else:
            default_a = values[0]
            default_b = values[0]

        self.cmb_a.set(default_a)
        self.cmb_b.set(default_b)

        self.reset_results()

    def reset_results(self):
        for label in (
            self.value_a,
            self.value_b,
            self.value_difference,
            self.value_variation,
            self.value_share_a,
            self.value_share_b,
            self.value_price_a,
            self.value_price_b,
        ):
            label.configure(text="—")

        self.lbl_insight.configure(
            text="Selecciona dos elementos y presiona Comparar."
        )
        self.draw_empty_chart()

    # =====================================================
    # CÁLCULOS
    # =====================================================
    def compare(self):
        """Calcula indicadores, dibuja el gráfico y genera hallazgos."""

        comparison = self.cmb_comparison.get()
        comparison_column = self.COMPARACIONES[comparison]
        metric_name = self.cmb_metric.get()
        metric_column = self.METRICAS[metric_name]
        element_a = self.cmb_a.get()
        element_b = self.cmb_b.get()

        if element_a in ("", "Sin datos") or element_b in ("", "Sin datos"):
            self.lbl_insight.configure(
                text="No existen datos para la combinación de filtros seleccionada."
            )
            return

        if element_a == element_b:
            self.lbl_insight.configure(
                text="Selecciona dos elementos diferentes para realizar la comparación."
            )
            return

        filtered = self.get_filtered_data()

        if comparison_column == "AÑO":
            comparison_values = pd.to_numeric(
                filtered[comparison_column], errors="coerce"
            )
            mask_a = comparison_values == int(element_a)
            mask_b = comparison_values == int(element_b)
        else:
            comparison_values = filtered[comparison_column].astype(str).str.strip()
            mask_a = comparison_values == element_a
            mask_b = comparison_values == element_b

        data_a = filtered.loc[mask_a]
        data_b = filtered.loc[mask_b]

        total_a = data_a[metric_column].sum()
        total_b = data_b[metric_column].sum()
        total_market = filtered[metric_column].sum()

        variation = self.calculate_variation(total_a, total_b)
        share_a = self.calculate_share(total_a, total_market)
        share_b = self.calculate_share(total_b, total_market)

        price_a = self.calculate_average_price(data_a)
        price_b = self.calculate_average_price(data_b)
        price_variation = self.calculate_variation(price_a, price_b)

        # Actualiza los títulos para que el usuario sepa qué representa cada tarjeta.
        absolute_difference = total_b - total_a

        self.title_a.configure(text=f"Valor de {element_a}")
        self.title_b.configure(text=f"Valor de {element_b}")
        self.title_share_a.configure(text=f"Participación de {element_a}")
        self.title_share_b.configure(text=f"Participación de {element_b}")
        self.title_price_a.configure(text=f"Precio promedio de {element_a}")
        self.title_price_b.configure(text=f"Precio promedio de {element_b}")

        self.value_a.configure(text=self.format_value(total_a, metric_name))
        self.value_b.configure(text=self.format_value(total_b, metric_name))
        self.value_difference.configure(
            text=self.format_signed_value(absolute_difference, metric_name)
        )
        self.value_variation.configure(text=self.format_percentage(variation))
        self.value_share_a.configure(text=self.format_share(share_a))
        self.value_share_b.configure(text=self.format_share(share_b))
        self.value_price_a.configure(text=f"S/ {price_a:,.2f} por kg")
        self.value_price_b.configure(
            text=(
                f"S/ {price_b:,.2f} por kg\n"
                f"Δ {self.format_percentage(price_variation)}"
            )
        )

        self.draw_chart(
            element_a,
            element_b,
            total_a,
            total_b,
            metric_name,
        )

        findings = self.generate_findings(
            element_a=element_a,
            element_b=element_b,
            metric_name=metric_name,
            variation=variation,
            share_a=share_a,
            share_b=share_b,
            total_a=total_a,
            total_b=total_b,
            price_a=price_a,
            price_b=price_b,
            price_variation=price_variation,
        )
        self.lbl_insight.configure(text=findings)

    @staticmethod
    def calculate_variation(value_a, value_b):
        if value_a == 0:
            return None
        return ((value_b - value_a) / value_a) * 100

    @staticmethod
    def calculate_share(value, total_market):
        if total_market == 0:
            return 0.0
        return (value / total_market) * 100

    @staticmethod
    def calculate_average_price(data):
        total_kilos = data["VENTA KILOS"].sum()
        if total_kilos == 0:
            return 0.0
        return data["VENTA SOLES"].sum() / total_kilos

    # =====================================================
    # GRÁFICO E INSIGHTS
    # =====================================================
    def draw_empty_chart(self):
        self.axis.clear()
        self.axis.text(
            0.5,
            0.5,
            "Presiona Comparar para generar el gráfico",
            ha="center",
            va="center",
            transform=self.axis.transAxes,
            fontsize=10,
        )
        self.axis.set_xticks([])
        self.axis.set_yticks([])
        for spine in self.axis.spines.values():
            spine.set_visible(False)
        self.chart_canvas.draw_idle()

    def draw_chart(self, element_a, element_b, total_a, total_b, metric_name):
        self.axis.clear()

        names = [self.shorten_text(element_a), self.shorten_text(element_b)]
        values = [total_a, total_b]

        bars = self.axis.bar(names, values, color=[Colors.PRIMARY, "#F39C12"])
        self.axis.set_title(
            f"{metric_name} — {self.get_period_text()}",
            fontsize=11,
            fontweight="bold",
        )
        self.axis.grid(axis="y", alpha=0.25)
        self.axis.set_axisbelow(True)

        maximum = max(values) if max(values) > 0 else 1
        self.axis.set_ylim(0, maximum * 1.20)

        # Evita la notación automática 1e6 y muestra S/ 1 M, 500 K, etc.
        self.axis.yaxis.set_major_formatter(
            FuncFormatter(
                lambda value, _position: self.axis_number(value, metric_name)
            )
        )

        for bar, value in zip(bars, values):
            self.axis.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + maximum * 0.025,
                self.compact_number(value, metric_name),
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )

        self.figure.tight_layout(pad=1.4)
        self.chart_canvas.draw_idle()

    def generate_findings(
        self,
        element_a,
        element_b,
        metric_name,
        variation,
        share_a,
        share_b,
        total_a,
        total_b,
        price_a,
        price_b,
        price_variation,
    ):
        findings = []

        period = self.get_period_text()
        findings.append(f"• Periodo analizado: {period}.")

        absolute_difference = total_b - total_a
        leader = element_b if total_b > total_a else element_a
        follower = element_a if total_b > total_a else element_b
        leader_value = max(total_a, total_b)
        follower_value = min(total_a, total_b)

        if variation is None:
            findings.append(
                f"• No es posible calcular el crecimiento porque {element_a} tiene valor cero."
            )
        elif variation > 0:
            findings.append(
                f"• {element_b} registra {abs(variation):,.2f}% más "
                f"{metric_name.lower()} que {element_a}."
            )
        elif variation < 0:
            findings.append(
                f"• {element_b} registra {abs(variation):,.2f}% menos "
                f"{metric_name.lower()} que {element_a}."
            )
        else:
            findings.append(
                f"• {element_a} y {element_b} tienen el mismo resultado en "
                f"{metric_name.lower()}."
            )

        findings.append(
            f"• La diferencia absoluta es "
            f"{self.format_signed_value(absolute_difference, metric_name)}."
        )

        if follower_value > 0:
            ratio = leader_value / follower_value
            if ratio >= 1.05:
                findings.append(
                    f"• {leader} alcanza aproximadamente {ratio:,.2f} veces "
                    f"el resultado de {follower}."
                )

        if share_a > share_b:
            findings.append(
                f"• {element_a} tiene mayor participación: "
                f"{self.format_share(share_a)} frente a "
                f"{self.format_share(share_b)} de {element_b}."
            )
        elif share_b > share_a:
            findings.append(
                f"• {element_b} tiene mayor participación: "
                f"{self.format_share(share_b)} frente a "
                f"{self.format_share(share_a)} de {element_a}."
            )
        else:
            findings.append(
                f"• Ambos elementos tienen una participación de "
                f"{self.format_share(share_a)}."
            )

        if price_a == 0 or price_b == 0 or price_variation is None:
            findings.append(
                "• No se pudo calcular la variación del precio promedio por kilogramo."
            )
        elif price_variation > 0:
            findings.append(
                f"• El precio promedio de {element_b} es "
                f"{abs(price_variation):,.2f}% mayor que el de {element_a} "
                f"(S/ {price_b:,.2f} vs. S/ {price_a:,.2f} por kg)."
            )
        elif price_variation < 0:
            findings.append(
                f"• El precio promedio de {element_b} es "
                f"{abs(price_variation):,.2f}% menor que el de {element_a} "
                f"(S/ {price_b:,.2f} vs. S/ {price_a:,.2f} por kg)."
            )
        else:
            findings.append(
                f"• Ambos tienen el mismo precio promedio: "
                f"S/ {price_a:,.2f} por kg."
            )

        # Recomendación orientativa, redactada sin afirmar causalidad.
        if total_a > total_b:
            leader_price = price_a
            follower_price = price_b
        else:
            leader_price = price_b
            follower_price = price_a

        if leader_value > follower_value and leader_price > 0 and follower_price > 0:
            if leader_price < follower_price:
                recommendation = (
                    f"{leader} combina mayor resultado con un precio promedio menor. "
                    "Conviene revisar si su ventaja está asociada a volumen, "
                    "cobertura comercial o promociones."
                )
            elif leader_price > follower_price:
                recommendation = (
                    f"{leader} lidera aun con un precio promedio mayor. "
                    "Esto podría relacionarse con posicionamiento, portafolio, "
                    "distribución o preferencia de marca."
                )
            else:
                recommendation = (
                    f"{leader} lidera con un precio promedio similar. "
                    "Conviene analizar cobertura, disponibilidad y mezcla de productos."
                )
            findings.append(f"• Lectura comercial: {recommendation}")

        return "\n\n".join(findings)

    def get_period_text(self):
        year = self.cmb_year.get()
        month = self.cmb_month.get()
        comparison = self.cmb_comparison.get()

        if comparison == "Año vs. Año":
            if month == "Todos":
                return "todos los meses de los años comparados"
            return f"{month} de los años comparados"

        if year == "Todos" and month == "Todos":
            return "todos los años y meses disponibles"
        if year != "Todos" and month == "Todos":
            return f"todo el año {year}"
        if year == "Todos" and month != "Todos":
            return f"{month} de todos los años"
        return f"{month} de {year}"

    # =====================================================
    # FORMATO
    # =====================================================
    @staticmethod
    def format_value(value, metric_name):
        if metric_name == "Venta en soles":
            return f"S/ {value:,.2f}"
        if metric_name == "Venta en kilos":
            return f"{value:,.2f} kg"
        return f"{value:,.0f} unidades"

    @staticmethod
    def format_percentage(value):
        if value is None:
            return "No calculable"
        return f"{value:,.2f}%"

    @staticmethod
    def format_signed_value(value, metric_name):
        sign = "+" if value > 0 else ("−" if value < 0 else "")
        absolute = abs(value)

        if metric_name == "Venta en soles":
            return f"{sign}S/ {absolute:,.2f}"
        if metric_name == "Venta en kilos":
            return f"{sign}{absolute:,.2f} kg"
        return f"{sign}{absolute:,.0f} unidades"

    @staticmethod
    def format_share(value):
        if value == 0:
            return "0.00%"
        if 0 < value < 0.01:
            return "< 0.01%"
        return f"{value:,.2f}%"

    @staticmethod
    def axis_number(value, metric_name):
        prefix = "S/ " if metric_name == "Venta en soles" else ""
        suffix = " kg" if metric_name == "Venta en kilos" else ""

        absolute = abs(value)
        if absolute >= 1_000_000:
            text = f"{value / 1_000_000:,.1f} M"
        elif absolute >= 1_000:
            text = f"{value / 1_000:,.0f} K"
        else:
            text = f"{value:,.0f}"

        return f"{prefix}{text}{suffix}"

    @staticmethod
    def compact_number(value, metric_name):
        prefix = "S/ " if metric_name == "Venta en soles" else ""
        suffix = " kg" if metric_name == "Venta en kilos" else ""

        absolute = abs(value)
        if absolute >= 1_000_000:
            text = f"{value / 1_000_000:,.2f} M"
        elif absolute >= 1_000:
            text = f"{value / 1_000:,.1f} K"
        else:
            text = f"{value:,.0f}"

        return f"{prefix}{text}{suffix}"

    @staticmethod
    def shorten_text(text, max_length=22):
        text = str(text)
        if len(text) <= max_length:
            return text
        return text[: max_length - 3] + "..."

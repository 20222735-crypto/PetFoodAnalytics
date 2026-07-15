"""
=========================================================
PETFOOD ANALYTICS
maps.py

Módulo de mapa de ventas.
- Mapa del Perú con departamentos como referencia visual.
- Colores de mapa de calor: verde = baja venta, amarillo = venta media, rojo = alta venta.
- Ranking de zonas comerciales según el Excel.
- Detalle al hacer clic en una zona/departamento.
=========================================================
"""

import os
import unicodedata
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
import numpy as np
from PIL import Image, ImageDraw, ImageTk, ImageChops, ImageFilter

from styles import Colors, Fonts
from export_utils import export_png, export_pdf

class SalesMapView(ctk.CTkFrame):
    """Vista interactiva de distribución geográfica de ventas."""

    LOW_COLOR = "#22C55E"      # verde
    MID_COLOR = "#FACC15"      # amarillo
    HIGH_COLOR = "#EF4444"     # rojo
    NO_DATA_COLOR = "#F8FAFC"  # gris claro
    SELECT_COLOR = "#2563EB"   # contorno suave para selección

    # Recorte del mapa original para que Perú ocupe más espacio.
    DISPLAY_CROP = (25, 130, 675, 955)

    # Departamentos que, por limitación del Excel, están agrupados como RESTO PROVINCIAS.
    REST_DEPARTMENTS = {
        "TUMBES", "AMAZONAS", "LORETO", "SAN MARTIN", "UCAYALI", "PASCO",
        "HUANCAVELICA", "AYACUCHO", "APURIMAC", "CUSCO", "MADRE DE DIOS",
        "PUNO", "MOQUEGUA", "TACNA"
    }

    # Relación entre departamentos del mapa y las zonas comerciales existentes en el Excel.
    DEPARTMENT_ZONES = {
        "TUMBES": ["RESTO PROVINCIAS"],
        "PIURA": ["PIURA"],
        "LAMBAYEQUE": ["CHICLAYO"],
        "CAJAMARCA": ["CAJAMARCA"],
        "AMAZONAS": ["RESTO PROVINCIAS"],
        "LORETO": ["RESTO PROVINCIAS"],
        "SAN MARTIN": ["RESTO PROVINCIAS"],
        "LA LIBERTAD": ["TRUJILLO"],
        "ANCASH": ["CHIMBOTE"],
        "HUANUCO": ["HUÁNUCO", "HUANUCO"],
        "UCAYALI": ["RESTO PROVINCIAS"],
        "PASCO": ["RESTO PROVINCIAS"],
        "JUNIN": ["HUANCAYO"],
        "LIMA": ["LIMA ANTIGUA", "LIMA ESTE", "LIMA MODERNA", "LIMA NORTE", "LIMA SUR"],
        "CALLAO": ["LIMA CALLAO"],
        "HUANCAVELICA": ["RESTO PROVINCIAS"],
        "ICA": ["ICA"],
        "AYACUCHO": ["RESTO PROVINCIAS"],
        "APURIMAC": ["RESTO PROVINCIAS"],
        "CUSCO": ["RESTO PROVINCIAS"],
        "MADRE DE DIOS": ["RESTO PROVINCIAS"],
        "AREQUIPA": ["AREQUIPA"],
        "PUNO": ["RESTO PROVINCIAS"],
        "MOQUEGUA": ["RESTO PROVINCIAS"],
        "TACNA": ["RESTO PROVINCIAS"],
    }

    # Departamento representativo para cuando se elige una zona comercial desde el ranking/filtro.
    ZONE_TO_DEPARTMENT = {
        "AREQUIPA": "AREQUIPA",
        "CAJAMARCA": "CAJAMARCA",
        "CHICLAYO": "LAMBAYEQUE",
        "CHIMBOTE": "ANCASH",
        "HUANCAYO": "JUNIN",
        "HUANUCO": "HUANUCO",
        "HUÁNUCO": "HUANUCO",
        "ICA": "ICA",
        "LIMA ANTIGUA": "LIMA",
        "LIMA CALLAO": "CALLAO",
        "LIMA ESTE": "LIMA",
        "LIMA MODERNA": "LIMA",
        "LIMA NORTE": "LIMA",
        "LIMA SUR": "LIMA",
        "PIURA": "PIURA",
        "RESTO PROVINCIAS": "LORETO",
        "TRUJILLO": "LA LIBERTAD",
    }

    DEPARTMENTS = {
        "TUMBES": {"name": "Tumbes", "center": (83, 222)},
        "PIURA": {"name": "Piura", "center": (96, 287)},
        "LAMBAYEQUE": {"name": "Lambayeque", "center": (110, 342)},
        "CAJAMARCA": {"name": "Cajamarca", "center": (173, 359)},
        "AMAZONAS": {"name": "Amazonas", "center": (197, 292)},
        "LORETO": {"name": "Loreto", "center": (374, 237)},
        "SAN MARTIN": {"name": "San Martín", "center": (260, 381)},
        "LA LIBERTAD": {"name": "La Libertad", "center": (178, 424)},
        "ANCASH": {"name": "Áncash", "center": (220, 501)},
        "HUANUCO": {"name": "Huánuco", "center": (299, 507)},
        "UCAYALI": {"name": "Ucayali", "center": (428, 521)},
        "PASCO": {"name": "Pasco", "center": (338, 548)},
        "JUNIN": {"name": "Junín", "center": (360, 601)},
        "LIMA": {"name": "Lima", "center": (236, 643)},
        "CALLAO": {"name": "Callao", "center": (219, 622)},
        "HUANCAVELICA": {"name": "Huancavelica", "center": (356, 641)},
        "ICA": {"name": "Ica", "center": (321, 740)},
        "AYACUCHO": {"name": "Ayacucho", "center": (394, 742)},
        "APURIMAC": {"name": "Apurímac", "center": (456, 724)},
        "CUSCO": {"name": "Cusco", "center": (491, 649)},
        "MADRE DE DIOS": {"name": "Madre de Dios", "center": (570, 590)},
        "AREQUIPA": {"name": "Arequipa", "center": (483, 821)},
        "PUNO": {"name": "Puno", "center": (594, 781)},
        "MOQUEGUA": {"name": "Moquegua", "center": (555, 871)},
        "TACNA": {"name": "Tacna", "center": (585, 911)},
    }

    # Zonas pequeñas del mapa que necesitan máscara manual para evitar que el relleno se salga.
    MANUAL_MASKS = {
        "TUMBES": [(66, 205), (95, 210), (108, 235), (90, 255), (65, 242)],
        "LAMBAYEQUE": [(90, 322), (132, 326), (145, 348), (122, 366), (92, 357)],
        "AMAZONAS": [(170, 248), (238, 268), (225, 355), (185, 372), (162, 315)],
        "SAN MARTIN": [(225, 335), (290, 360), (292, 450), (245, 465), (218, 400)],
        "LA LIBERTAD": [(155, 395), (222, 400), (222, 445), (170, 455), (150, 425)],
        "ANCASH": [(195, 460), (262, 475), (262, 545), (225, 580), (185, 530)],
        "HUANUCO": [(255, 450), (362, 480), (360, 557), (300, 574), (250, 520)],
        "PASCO": [(305, 535), (374, 540), (382, 592), (330, 604), (300, 570)],
        "ICA": [(300, 700), (346, 725), (340, 785), (315, 798), (292, 755)],
        # Lima necesita una máscara amplia porque el mapa base separa visualmente
        # "Región de Lima" y "Lima". Se pinta como una sola zona departamental.
        "LIMA": [
            (198, 532), (222, 538), (248, 560), (274, 586), (292, 620),
            (286, 660), (265, 693), (235, 690), (219, 657), (205, 618),
            (193, 575)
        ],
        "CALLAO": [(202, 607), (225, 606), (235, 623), (222, 642), (201, 636), (196, 620)],
    }

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.source_df = None
        self.department_summary = {}
        self.zone_summary = []
        self.selected_department = None
        self.selected_zone_norm = None
        self.selected_zone_label = None
        self.threshold_low = 0
        self.threshold_high = 0
        self._last_data_signature = None
        self._resize_after_id = None

        self.base_image = self.load_reference_image()
        self.department_masks = self.create_department_masks()
        self.rendered_image_full = self.base_image.copy()
        self.tk_map_image = None
        self.last_scale = 1
        self.last_offset_x = 0
        self.last_offset_y = 0

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=2)

        self.create_title()
        self.create_content()

    # =====================================================
    # ESTRUCTURA VISUAL
    # =====================================================

    def create_title(self):
        self.top_text = ctk.CTkFrame(self, fg_color=Colors.CARD)
        self.top_text.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0, pady=(0, 8))

        ctk.CTkLabel(
            self.top_text,
            text="🗺️ Mapa de Ventas",
            font=Fonts.SUBTITLE,
            text_color=Colors.TEXT,
        ).pack(anchor="w", padx=18, pady=(10, 2))

        description = (
            "Distribución geográfica de las ventas por zonas comerciales. "
            "Verde = venta baja, amarillo = venta media, rojo = venta alta. "
            "Haz clic en el mapa o en el ranking para ver el detalle."
        )
        ctk.CTkLabel(
            self.top_text,
            text=description,
            font=Fonts.NORMAL,
            text_color=Colors.TEXT_LIGHT,
            wraplength=980,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 10))

    def create_content(self):
        self.map_card = ctk.CTkFrame(self, fg_color=Colors.CARD)
        self.map_card.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=0)
        self.map_card.grid_rowconfigure(1, weight=1)
        self.map_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.map_card,
            text="Mapa de calor geográfico de ventas (Kg)",
            font=Fonts.CARD_TITLE,
            text_color=Colors.TEXT,
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(12, 3))

        self.canvas_frame = ctk.CTkFrame(self.map_card, fg_color="transparent")
        self.canvas_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self.canvas_frame.grid_rowconfigure(0, weight=1)
        self.canvas_frame.grid_columnconfigure(0, weight=1)

        self.map_canvas = tk.Canvas(self.canvas_frame, bg="white", highlightthickness=0, bd=0)
        self.map_canvas.grid(row=0, column=0, sticky="nsew")
        self.map_canvas.bind("<Configure>", self.schedule_draw_map)
        self.map_canvas.bind("<Button-1>", self.handle_click)

        self.side_card = ctk.CTkFrame(self, fg_color="transparent")
        self.side_card.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=0)
        self.side_card.grid_rowconfigure(0, weight=1)
        self.side_card.grid_rowconfigure(1, weight=1)
        self.side_card.grid_columnconfigure(0, weight=1)

        self.ranking_card = ctk.CTkFrame(self.side_card, fg_color=Colors.CARD)
        self.ranking_card.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        self.ranking_card.grid_rowconfigure(1, weight=1)
        self.ranking_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.ranking_card,
            text="Ranking de zonas",
            font=Fonts.CARD_TITLE,
            text_color=Colors.TEXT,
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(12, 3))

        self.ranking_list = ctk.CTkScrollableFrame(self.ranking_card, fg_color="transparent")
        self.ranking_list.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))
        self.ranking_list.grid_columnconfigure(0, weight=1)

        self.detail_card = ctk.CTkFrame(self.side_card, fg_color=Colors.CARD)
        self.detail_card.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        self.detail_card.grid_columnconfigure(0, weight=1)

    # =====================================================
    # ACTUALIZACIÓN PÚBLICA
    # =====================================================

    def update_view(self, df, selected_zone=None):
        selected_zone = selected_zone if selected_zone not in (None, "Todas") else None
        selected_zone_norm = self.normalize(selected_zone) if selected_zone else None
        signature = self.build_signature(df, selected_zone_norm)

        if signature != self._last_data_signature:
            self._last_data_signature = signature
            self.source_df = df.copy() if df is not None else df
            self.selected_zone_norm = selected_zone_norm
            self.selected_zone_label = selected_zone
            self.department_summary = self.build_department_summary(self.source_df)
            self.zone_summary = self.build_zone_ranking(self.source_df)
            self.calculate_thresholds()

            if selected_zone_norm:
                self.selected_department = self.ZONE_TO_DEPARTMENT.get(selected_zone_norm, self.get_top_department())
            elif not self.selected_department:
                self.selected_department = self.get_top_department()

            self.rendered_image_full = self.build_colored_map()

        # Aunque no cambien los datos, se refrescan ranking y detalle para evitar paneles vacíos al volver de otra pestaña.
        self.draw_map()
        self.draw_ranking()
        self.draw_detail()

    def build_signature(self, df, selected_zone_norm):
        if df is None or df.empty:
            return (0, 0, 0, selected_zone_norm)
        return (
            len(df),
            round(float(df["VENTA KILOS"].sum()), 2),
            round(float(df["VENTA SOLES"].sum()), 2),
            selected_zone_norm,
        )

    # =====================================================
    # DATOS
    # =====================================================

    def build_department_summary(self, df):
        summary = {}
        rest_count = max(len(self.REST_DEPARTMENTS), 1)

        for dept_key, zones in self.DEPARTMENT_ZONES.items():
            subset = self.filter_by_zones(df, zones)
            total_kg = float(subset["VENTA KILOS"].sum()) if subset is not None and not subset.empty else 0.0
            total_soles = float(subset["VENTA SOLES"].sum()) if subset is not None and not subset.empty else 0.0
            total_units = float(subset["VENTA UNIDADES"].sum()) if subset is not None and not subset.empty else 0.0

            # El color debe depender directamente de la venta de la zona comercial del Excel.
            # Si varios departamentos pertenecen a RESTO PROVINCIAS, todos comparten ese color
            # porque el Excel no desagrega esa zona en departamentos individuales.
            color_kg = total_kg

            summary[dept_key] = {
                "kg": total_kg,
                "soles": total_soles,
                "units": total_units,
                "color_kg": color_kg,
                "zones": zones,
                "is_rest_bucket": dept_key in self.REST_DEPARTMENTS,
            }
        return summary

    def build_zone_ranking(self, df):
        if df is None or df.empty or "ZONAS" not in df.columns:
            return []

        national_kg = float(df["VENTA KILOS"].sum()) if len(df) else 0.0
        grouped = (
            df.groupby("ZONAS", dropna=False)
            .agg({"VENTA KILOS": "sum", "VENTA SOLES": "sum", "VENTA UNIDADES": "sum"})
            .reset_index()
            .sort_values("VENTA KILOS", ascending=False)
        )

        output = []
        for _, row in grouped.iterrows():
            zone = str(row["ZONAS"])
            kg = float(row["VENTA KILOS"])
            pct = (kg / national_kg * 100) if national_kg else 0.0
            norm = self.normalize(zone)
            output.append({
                "zone": zone,
                "zone_norm": norm,
                "kg": kg,
                "soles": float(row["VENTA SOLES"]),
                "units": float(row["VENTA UNIDADES"]),
                "pct": pct,
                "dept": self.ZONE_TO_DEPARTMENT.get(norm),
            })
        return output

    def calculate_thresholds(self):
        values = sorted(item["color_kg"] for item in self.department_summary.values() if item["color_kg"] > 0)
        if not values:
            self.threshold_low = 0
            self.threshold_high = 0
            return
        low_index = max(int(len(values) * 0.33) - 1, 0)
        high_index = max(int(len(values) * 0.66) - 1, 0)
        self.threshold_low = values[low_index]
        self.threshold_high = values[high_index]

    def filter_by_zones(self, df, zones):
        if df is None or df.empty:
            return df.iloc[0:0] if df is not None else df
        normalized_zones = {self.normalize(zone) for zone in zones}
        if "ZONAS_NORM" in df.columns:
            return df[df["ZONAS_NORM"].isin(normalized_zones)]
        zone_series = df["ZONAS"].astype(str).map(self.normalize)
        return df[zone_series.isin(normalized_zones)]

    def filter_by_zone_norm(self, df, zone_norm):
        if df is None or df.empty:
            return df.iloc[0:0] if df is not None else df
        if "ZONAS_NORM" in df.columns:
            return df[df["ZONAS_NORM"] == zone_norm]
        return df[df["ZONAS"].astype(str).map(self.normalize) == zone_norm]

    def get_top_department(self):
        if not self.department_summary:
            return None
        return max(self.department_summary, key=lambda key: self.department_summary[key]["color_kg"])

    # =====================================================
    # MAPA BASE Y MÁSCARAS
    # =====================================================

    def load_reference_image(self):
        base_dir = os.path.dirname(__file__)
        png_path = os.path.join(base_dir, "peru_departamentos_referencia.png")
        gif_path = os.path.join(base_dir, "peru_departamentos_referencia.gif")
        image_path = png_path if os.path.exists(png_path) else gif_path

        try:
            return Image.open(image_path).convert("RGBA")
        except Exception:
            messagebox.showwarning(
                "Mapa no encontrado",
                "No se encontró el mapa de referencia. Se mostrará un lienzo vacío."
            )
            return Image.new("RGBA", (713, 984), "white")

    def create_department_masks(self):
        masks = {}
        rgb_original = self.base_image.convert("RGB")
        rgb = self.clean_reference_for_floodfill(rgb_original)
        marker = (255, 0, 255)

        for dept_key, dept in self.DEPARTMENTS.items():
            mask = Image.new("L", rgb.size, 0)

            if dept_key in self.MANUAL_MASKS:
                draw = ImageDraw.Draw(mask)
                draw.polygon(self.MANUAL_MASKS[dept_key], fill=255)
                masks[dept_key] = mask
                continue

            seed = self.find_background_seed(rgb, dept["center"])
            tmp = rgb.copy()
            try:
                ImageDraw.floodfill(tmp, seed, marker, thresh=25)
                arr = np.array(tmp)
                marker_mask = np.all(arr == marker, axis=2).astype(np.uint8) * 255
                mask = Image.fromarray(marker_mask, mode="L")
            except Exception:
                cx, cy = dept["center"]
                draw = ImageDraw.Draw(mask)
                draw.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=255)

            filled_pixels = int(np.array(mask).sum() / 255)
            if filled_pixels > 90000 or filled_pixels < 30:
                cx, cy = dept["center"]
                draw = ImageDraw.Draw(mask)
                draw.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=255)

            masks[dept_key] = mask

        return masks

    def clean_reference_for_floodfill(self, rgb_image):
        """Mantiene el mapa original para respetar fronteras y evitar rellenos que se escapen."""
        return rgb_image.copy()

    def find_background_seed(self, rgb_image, center):
        x, y = center
        width, height = rgb_image.size

        def is_background(px):
            r, g, b = px
            return r > 225 and g > 225 and b > 225

        if 0 <= x < width and 0 <= y < height and is_background(rgb_image.getpixel((x, y))):
            return x, y

        for radius in range(1, 70):
            for dx in range(-radius, radius + 1):
                for dy in (-radius, radius):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < width and 0 <= yy < height and is_background(rgb_image.getpixel((xx, yy))):
                        return xx, yy
            for dy in range(-radius + 1, radius):
                for dx in (-radius, radius):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < width and 0 <= yy < height and is_background(rgb_image.getpixel((xx, yy))):
                        return xx, yy
        return x, y

    # =====================================================
    # DIBUJO DEL MAPA
    # =====================================================

    def build_colored_map(self):
        rendered = self.base_image.convert("RGBA").copy()

        # Relleno de calor: sólido pero legible. La opacidad alta ayuda a que
        # departamentos pequeños como Lima/Callao no se vean "sin pintar".
        for dept_key, mask in self.department_masks.items():
            color = self.color_for_department(dept_key)
            alpha = 0 if color == self.NO_DATA_COLOR else 172
            overlay = Image.new("RGBA", rendered.size, self.hex_to_rgba(color, alpha))
            rendered = Image.composite(overlay, rendered, mask)

        original = self.base_image.convert("RGBA")
        arr = np.array(original.convert("RGB"))
        # Restituir fronteras, nombres, escala y textos del mapa original sobre el color.
        line_mask_arr = ~((arr[:, :, 0] > 242) & (arr[:, :, 1] > 242) & (arr[:, :, 2] > 242))
        line_mask = Image.fromarray((line_mask_arr.astype(np.uint8) * 255), mode="L")
        rendered = Image.composite(original, rendered, line_mask)

        # Contorno de selección: fino y sobrio. Antes era azul grueso y hacía que el mapa se viera cargado.
        for dept_key in self.selected_departments_for_outline():
            mask = self.department_masks.get(dept_key)
            if mask is None:
                continue
            edge = ImageChops.difference(mask.filter(ImageFilter.MaxFilter(3)), mask)
            outline = Image.new("RGBA", rendered.size, self.hex_to_rgba(self.SELECT_COLOR, 165))
            rendered = Image.composite(outline, rendered, edge)

        return rendered

    def selected_departments_for_outline(self):
        if not self.selected_department:
            return []

        # RESTO PROVINCIAS agrupa muchos departamentos. Si se remarcan todos a la vez,
        # el mapa se ve saturado. Por eso se resalta solo el departamento clickeado
        # o representativo, manteniendo el detalle agregado al costado.
        if self.selected_zone_norm == self.normalize("RESTO PROVINCIAS"):
            return [self.selected_department]

        if self.selected_zone_norm:
            depts = []
            for dept_key, zones in self.DEPARTMENT_ZONES.items():
                if self.selected_zone_norm in {self.normalize(z) for z in zones}:
                    depts.append(dept_key)
            return depts or [self.selected_department]

        return [self.selected_department]

    def schedule_draw_map(self, event=None):
        if self._resize_after_id:
            try:
                self.after_cancel(self._resize_after_id)
            except Exception:
                pass
        self._resize_after_id = self.after(120, self.draw_map)

    def draw_map(self):
        self._resize_after_id = None
        self.map_canvas.delete("all")

        if self.rendered_image_full is None:
            return

        canvas_w = max(self.map_canvas.winfo_width(), 10)
        canvas_h = max(self.map_canvas.winfo_height(), 10)
        crop = self.DISPLAY_CROP
        cropped = self.rendered_image_full.crop(crop)
        img_w, img_h = cropped.size

        scale = min((canvas_w - 20) / img_w, (canvas_h - 52) / img_h)
        scale = max(scale, 0.1)
        new_w = max(int(img_w * scale), 1)
        new_h = max(int(img_h * scale), 1)
        offset_x = (canvas_w - new_w) / 2
        offset_y = 5

        self.last_scale = scale
        self.last_offset_x = offset_x
        self.last_offset_y = offset_y

        resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
        self.tk_map_image = ImageTk.PhotoImage(resized)
        self.map_canvas.create_image(offset_x, offset_y, anchor="nw", image=self.tk_map_image)
        self.draw_canvas_legend(canvas_w, canvas_h)

    def draw_canvas_legend(self, width, height):
        x0 = max(width - 270, 20)
        y0 = max(height - 42, 20)
        self.map_canvas.create_text(
            x0,
            y0 - 14,
            text="Leyenda: menor venta → mayor venta",
            anchor="w",
            fill=Colors.TEXT_LIGHT,
            font=("Segoe UI", 9),
        )
        items = [(self.LOW_COLOR, "Bajo"), (self.MID_COLOR, "Medio"), (self.HIGH_COLOR, "Alto")]
        x = x0
        for color, text in items:
            self.map_canvas.create_rectangle(x, y0, x + 18, y0 + 13, fill=color, outline="")
            self.map_canvas.create_text(x + 24, y0 + 6, text=text, anchor="w", fill=Colors.TEXT_LIGHT, font=("Segoe UI", 8))
            x += 68

    def color_for_department(self, dept_key):
        kg = self.department_summary.get(dept_key, {}).get("color_kg", 0)
        if kg <= 0:
            return self.NO_DATA_COLOR
        if kg <= self.threshold_low:
            return self.LOW_COLOR
        if kg <= self.threshold_high:
            return self.MID_COLOR
        return self.HIGH_COLOR

    # =====================================================
    # CLIC EN MAPA
    # =====================================================

    def canvas_to_image_coords(self, event):
        crop_left, crop_top, _, _ = self.DISPLAY_CROP
        x = crop_left + (event.x - self.last_offset_x) / self.last_scale
        y = crop_top + (event.y - self.last_offset_y) / self.last_scale
        return int(x), int(y)

    def department_at_event(self, event):
        x, y = self.canvas_to_image_coords(event)
        if not (0 <= x < self.base_image.width and 0 <= y < self.base_image.height):
            return None

        for dept_key, mask in self.department_masks.items():
            try:
                if mask.getpixel((x, y)) > 0:
                    return dept_key
            except Exception:
                pass
        return None

    def handle_click(self, event):
        dept = self.department_at_event(event)
        if dept:
            self.select_department(dept)

    # =====================================================
    # RANKING Y DETALLE
    # =====================================================

    def draw_ranking(self):
        for widget in self.ranking_list.winfo_children():
            widget.destroy()

        if not self.zone_summary:
            ctk.CTkLabel(
                self.ranking_list,
                text="No hay datos para mostrar.",
                text_color=Colors.TEXT_LIGHT
            ).pack(anchor="w", padx=8, pady=8)
            return

        for idx, item in enumerate(self.zone_summary, start=1):
            active = item["zone_norm"] == self.selected_zone_norm
            row_color = "#E0E7FF" if active else "#F3F4F6"
            border_color = self.SELECT_COLOR if active else row_color
            frame = ctk.CTkFrame(
                self.ranking_list,
                fg_color=row_color,
                corner_radius=8,
                border_width=1,
                border_color=border_color,
            )
            frame.pack(fill="x", padx=4, pady=4)

            title = ctk.CTkLabel(
                frame,
                text=f"#{idx} {item['zone']}",
                font=Fonts.SMALL,
                text_color=Colors.TEXT,
                anchor="w",
            )
            title.pack(fill="x", padx=10, pady=(7, 0))

            detail = ctk.CTkLabel(
                frame,
                text=f"{self.format_number(item['kg'])} Kg  |  {item['pct']:.1f}% del total",
                font=Fonts.SMALL,
                text_color=Colors.TEXT_LIGHT,
                anchor="w",
            )
            detail.pack(fill="x", padx=10, pady=(0, 7))

            for widget in (frame, title, detail):
                widget.bind("<Button-1>", lambda e, zone=item["zone"]: self.select_zone(zone))
                widget.configure(cursor="hand2")

    def draw_detail(self):
        for widget in self.detail_card.winfo_children():
            widget.destroy()

        if self.source_df is None or self.source_df.empty:
            ctk.CTkLabel(
                self.detail_card,
                text="No hay datos para mostrar.",
                font=Fonts.NORMAL,
                text_color=Colors.TEXT_LIGHT,
            ).pack(anchor="w", padx=18, pady=18)
            return

        subset, title, subtitle = self.get_detail_subset()
        kg = float(subset["VENTA KILOS"].sum()) if subset is not None and not subset.empty else 0.0
        soles = float(subset["VENTA SOLES"].sum()) if subset is not None and not subset.empty else 0.0
        national = float(self.source_df["VENTA KILOS"].sum()) if len(self.source_df) else 0.0
        participation = (kg / national * 100) if national else 0.0
        avg_price = (soles / kg) if kg else 0.0

        brand_text = self.top_values(subset, "MARCA", limit=3)
        manufacturer_text = self.top_values(subset, "FABRICANTE", limit=1)

        ctk.CTkLabel(
            self.detail_card,
            text=title,
            font=Fonts.CARD_TITLE,
            text_color=Colors.TEXT,
        ).pack(anchor="w", padx=18, pady=(16, 4))

        if subtitle:
            ctk.CTkLabel(
                self.detail_card,
                text=subtitle,
                font=Fonts.SMALL,
                text_color=Colors.TEXT_LIGHT,
                wraplength=380,
                justify="left",
            ).pack(anchor="w", padx=18, pady=(0, 8))

        rows = [
            ("Venta Total", f"{self.format_number(kg)} Kg"),
            ("Precio promedio", f"S/ {avg_price:,.2f} por Kg"),
            ("Marcas líderes", brand_text),
            ("Fabricante líder", manufacturer_text),
            ("Participación nacional", f"{participation:.1f}%"),
        ]

        for label, value in rows:
            line = ctk.CTkFrame(self.detail_card, fg_color="transparent")
            line.pack(fill="x", padx=18, pady=4)
            ctk.CTkLabel(
                line,
                text=f"{label}:",
                font=Fonts.SMALL,
                text_color=Colors.TEXT_LIGHT,
                width=140,
                anchor="w",
            ).pack(side="left")
            ctk.CTkLabel(
                line,
                text=value,
                font=Fonts.SMALL,
                text_color=Colors.TEXT,
                anchor="w",
                justify="left",
                wraplength=260,
            ).pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            self.detail_card,
            text="Objetivo: comparar rápidamente dónde se concentran las ventas y el rendimiento de cada zona.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_LIGHT,
            wraplength=380,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(12, 14))

    def get_detail_subset(self):
        if self.selected_zone_norm:
            subset = self.filter_by_zone_norm(self.source_df, self.selected_zone_norm)
            zone_name = self.selected_zone_label or self.zone_label_from_norm(self.selected_zone_norm)
            if self.selected_zone_norm == self.normalize("RESTO PROVINCIAS") and self.selected_department in self.REST_DEPARTMENTS:
                dept_name = self.DEPARTMENTS[self.selected_department]["name"]
                return subset, f"Detalle de {dept_name}", "Agrupado comercialmente como RESTO PROVINCIAS en el Excel."
            return subset, f"Detalle de {zone_name}", "Zona comercial seleccionada."

        if not self.selected_department:
            self.selected_department = self.get_top_department()

        zones = self.DEPARTMENT_ZONES.get(self.selected_department, [])
        subset = self.filter_by_zones(self.source_df, zones)
        dept_name = self.DEPARTMENTS[self.selected_department]["name"]

        if self.selected_department in self.REST_DEPARTMENTS:
            return subset, f"Detalle de {dept_name}", "Este departamento está agrupado en RESTO PROVINCIAS en el Excel."
        if len(zones) > 1:
            return subset, f"Detalle de {dept_name}", "Agrupa zonas comerciales: " + ", ".join(zones)
        return subset, f"Detalle de {dept_name}", "Zona comercial: " + ", ".join(zones)

    def select_department(self, dept_key):
        self.selected_department = dept_key
        zones = self.DEPARTMENT_ZONES.get(dept_key, [])

        # Si el departamento pertenece al bloque RESTO PROVINCIAS, se mantiene ese agregado
        # para los cálculos, pero el título del detalle conserva el departamento clickeado.
        if dept_key in self.REST_DEPARTMENTS:
            self.selected_zone_norm = self.normalize("RESTO PROVINCIAS")
            self.selected_zone_label = "RESTO PROVINCIAS"
        elif len({self.normalize(z) for z in zones}) == 1:
            self.selected_zone_norm = self.normalize(zones[0])
            self.selected_zone_label = zones[0]
        else:
            self.selected_zone_norm = None
            self.selected_zone_label = None

        self.rendered_image_full = self.build_colored_map()
        self.draw_map()
        self.draw_ranking()
        self.draw_detail()

    def select_zone(self, zone_name):
        self.selected_zone_norm = self.normalize(zone_name)
        self.selected_zone_label = zone_name
        self.selected_department = self.ZONE_TO_DEPARTMENT.get(self.selected_zone_norm, self.get_top_department())
        self.rendered_image_full = self.build_colored_map()
        self.draw_map()
        self.draw_ranking()
        self.draw_detail()

    # =====================================================
    # UTILIDADES
    # =====================================================

    def zone_label_from_norm(self, zone_norm):
        for item in self.zone_summary:
            if item["zone_norm"] == zone_norm:
                return item["zone"]
        return zone_norm

    def top_values(self, df, column, limit=3):
        if df is None or df.empty or column not in df.columns:
            return "Sin datos"
        data = df.groupby(column)["VENTA KILOS"].sum().sort_values(ascending=False).head(limit)
        if data.empty:
            return "Sin datos"
        return ", ".join(str(value) for value in data.index)

    def hex_to_rgba(self, color, alpha):
        color = color.lstrip("#")
        return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)

    def format_number(self, value):
        return f"{value:,.0f}"

    def normalize(self, text):
        text = str(text).strip().upper()
        return "".join(
            char for char in unicodedata.normalize("NFD", text)
            if unicodedata.category(char) != "Mn"
        )

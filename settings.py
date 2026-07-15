"""
=========================================================
PETFOOD ANALYTICS
settings.py
=========================================================
"""

import customtkinter as ctk

from tkinter import messagebox

from styles import Colors, Fonts
from tkinter import filedialog

try:
    from reportlab.platypus import SimpleDocTemplate
    from reportlab.platypus import Paragraph
    from reportlab.platypus import Spacer
    from reportlab.lib.styles import getSampleStyleSheet
except Exception:
    SimpleDocTemplate = None
    Paragraph = None
    Spacer = None
    getSampleStyleSheet = None
import pyautogui
import time

from datetime import datetime
from PIL import Image

class Settings(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.configure(
            fg_color=Colors.BACKGROUND
        )

        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_theme()
        self.create_exports()
        self.create_information()

    # ==================================================
    # ENCABEZADO
    # ==================================================

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            height=70
        )

        header.pack(
            fill="x",
            padx=20,
            pady=(20,10)
        )

        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="⚙ Configuración",
            font=Fonts.TITLE
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )

    # ==================================================
    # TEMA
    # ==================================================

    def create_theme(self):

        frame = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD
        )

        frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            frame,
            text="Modo de Apariencia",
            font=Fonts.SUBTITLE
        ).pack(
            anchor="w",
            padx=20,
            pady=(15,10)
        )

        self.option_theme = ctk.CTkOptionMenu(

            frame,

            values=[
                "Claro",
                "Oscuro",
                "Sistema"
            ],

            command=self.change_theme

        )

        self.option_theme.pack(
            padx=20,
            pady=(0,15),
            anchor="w"
        )

    # ==================================================
    # EXPORTACIONES
    # ==================================================

    def create_exports(self):

        frame = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD
        )

        frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            frame,
            text="Exportaciones",
            font=Fonts.SUBTITLE
        ).pack(
            anchor="w",
            padx=20,
            pady=(15,10)
        )

        ctk.CTkButton(

            frame,

            text="📄 Exportar Dashboard a PDF",

            command=self.export_pdf

        ).pack(
            padx=20,
            pady=5,
            anchor="w"
        )

        ctk.CTkButton(

            frame,

           text="📊 Exportar Base de Datos",

            command=self.export_excel

        ).pack(
            padx=20,
            pady=5,
            anchor="w"
        )
        
        ctk.CTkButton(

            frame,

            text="🖼 Exportar Dashboard (PNG)",

            command=self.export_png

        ).pack(

            padx=20,

            pady=5,

            anchor="w"

        )
        
        ctk.CTkButton(

            frame,

            text="ℹ Acerca del Proyecto",

            command=self.about

        ).pack(

            padx=20,

            pady=(5,15),

            anchor="w"

        )

    # ==================================================
    # INFORMACIÓN
    # ==================================================

    def create_information(self):

        frame = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(10,20)
        )

        texto = """

        🐶 PETFOOD ANALYTICS

        Versión 1.0


        Proyecto Final

        Ingeniería Industrial


        Módulos implementados

        📊 Dashboard

        📂 Gestión de Datos

        🗺 Mapa de Ventas

        ⚙ Configuración

        """

        ctk.CTkLabel(

            frame,

            text=texto,

            justify="left",

            font=Fonts.NORMAL

        ).pack(

            anchor="w",

            padx=20,

            pady=20

        )

    # ==================================================
    # CAMBIAR TEMA
    # ==================================================

    def change_theme(self, opcion):

        if opcion == "Claro":

            ctk.set_appearance_mode("light")

        elif opcion == "Oscuro":

            ctk.set_appearance_mode("dark")

        else:

            ctk.set_appearance_mode("system")

    # ==================================================
    # EXPORTAR PDF
    # ==================================================

    def export_pdf(self):

        archivo = filedialog.asksaveasfilename(

            defaultextension=".pdf",

            filetypes=[
                ("PDF", "*.pdf")
            ]

        )

        if archivo == "":
            return

        try:

            if SimpleDocTemplate is None:
                messagebox.showerror(
                    "Falta librería",
                    "Para exportar PDF instala reportlab con: python -m pip install reportlab"
                )
                return

            pdf = SimpleDocTemplate(archivo)

            estilos = getSampleStyleSheet()

            elementos = []

            elementos.append(
                Paragraph(
                    "<b>PETFOOD ANALYTICS</b>",
                    estilos["Title"]
                )
            )

            elementos.append(Spacer(1,20))

            elementos.append(
                Paragraph(
                    "Reporte generado desde el módulo Configuración.",
                    estilos["BodyText"]
                )
            )

            elementos.append(Spacer(1,15))

            elementos.append(
                Paragraph(
                    "<b>Versión:</b> 1.0",
                    estilos["BodyText"]
                )
            )

            elementos.append(
                Paragraph(
                    "<b>Proyecto:</b> PetFood Analytics",
                    estilos["BodyText"]
                )
            )

            elementos.append(
                Paragraph(
                    "<b>Módulos:</b>",
                    estilos["Heading2"]
                )
            )

            modulos = [

                "Dashboard",

                "Gestión de Datos",

                "Ventas",

                "Mapas",

                "Insights"

            ]

            for modulo in modulos:

                elementos.append(

                    Paragraph(

                        "• " + modulo,

                        estilos["BodyText"]

                    )

                )

            pdf.build(elementos)

            messagebox.showinfo(

                "Correcto",

                "PDF generado correctamente."

            )

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )

    # ==================================================
    # EXPORTAR EXCEL
    # ==================================================

    def export_excel(self):

        messagebox.showinfo(

            "Información",

            "Utilice el módulo Gestión de Datos para exportar Excel."

        )
    # ==================================================
    # EXPORTAR PNG
    # ==================================================

    def export_png(self):

        archivo = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imagen PNG","*.png")]
            )

        if archivo == "":
            return
        try:

            # Esperar medio segundo para que desaparezca el diálogo
            self.after(500)

            self.update()

            time.sleep(0.5)

            ventana = self.winfo_toplevel()

            x = ventana.winfo_rootx()
            y = ventana.winfo_rooty()

            ancho = ventana.winfo_width()
            alto = ventana.winfo_height()

            imagen = pyautogui.screenshot(

                region=(x, y, ancho, alto)

            )

            imagen.save(archivo)

            messagebox.showinfo(

                "Correcto",

                "Imagen exportada correctamente."

            )

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )
    # ==================================================
    # ACERCA DEL PROYECTO
    # ==================================================

    def about(self):

        messagebox.showinfo(

            "PetFood Analytics",

            """

PETFOOD ANALYTICS

Versión 1.0

Proyecto Final

Ingeniería Industrial


Integrantes

👤 Matias Venegas

👤 Dariana Pesantes

👤 Karol Moquillaza

👤 Gianfranco Pittman


Módulos

📊 Dashboard

📂 Gestión de Datos

🗺 Mapa de Ventas

⚙ Configuración

2026

            """

        )

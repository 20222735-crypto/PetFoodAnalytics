"""
=========================================================
PETFOOD ANALYTICS
Sistema de Inteligencia Comercial

Archivo principal
=========================================================
"""

import customtkinter as ctk

from tkinter import messagebox

from styles import Colors, Fonts

from dashboard import Dashboard
from data_management import DataManagement
from sales import Sales
from maps import SalesMapView
from insights import Insights
from settings import Settings


# ---------------------------------------------------------
# Configuración General
# ---------------------------------------------------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")
class PetFoodAnalytics(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("PetFood Analytics")

        self.geometry("1550x900")

        self.minsize(1400,800)

        self.configure(
            fg_color=Colors.BACKGROUND
        )

        try:
            self.state("zoomed")
        except:
            pass

        self.grid_rowconfigure(0,weight=1)
        self.grid_columnconfigure(1,weight=1)

        self.create_sidebar()

        self.create_container()

        self.create_pages()

        self.current_page = "dashboard"

        self.show_page("dashboard")
    # =====================================================
    # CONTENEDOR PRINCIPAL
    # =====================================================

    def create_container(self):

        self.main = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self.create_header()

        self.container = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.container.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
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

            pady=(20,10)

        )

        self.header.grid_propagate(False)
        self.lbl_title = ctk.CTkLabel(

            self.header,

            text="Dashboard",

            font=("Segoe UI",24,"bold")

        )

        self.lbl_title.pack(

            side="left",

            padx=20

        )
        self.lbl_time = ctk.CTkLabel(

        self.header,

        text="",

        font=("Segoe UI",14)

        )

        self.lbl_time.pack(

            side="right",

            padx=20

        )

        self.update_clock()

    # =====================================================
    # CREAR PÁGINAS
    # =====================================================

    def create_pages(self):

        self.pages = {}

        self.pages["dashboard"] = Dashboard(self.container)

        self.pages["data"] = DataManagement(self.container)

        self.pages["sales"] = Sales(self.container)

        self.pages["maps"] = SalesMapView(self.container)

        self.pages["insights"] = Insights(self.container)

        self.pages["settings"] = Settings(self.container)

        for pagina in self.pages.values():

            pagina.grid(

                row=0,

                column=0,

                sticky="nsew"

            )
    # =====================================================
    # SIDEBAR
    # =====================================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(

            self,

            width=240,

            fg_color=Colors.SIDEBAR,

            corner_radius=0

        )

        self.sidebar.grid(

            row=0,

            column=0,

            sticky="ns"

        )

        self.sidebar.grid_propagate(False)
        # -------------------------
        # Logo
        # -------------------------

        ctk.CTkLabel(

            self.sidebar,

            text="🐾",

            font=("Segoe UI Emoji",48)

        ).pack(

            pady=(25,5)

        )

        ctk.CTkLabel(

            self.sidebar,

            text="PETFOOD\nANALYTICS",

            font=("Segoe UI",20,"bold"),

            justify="center",

            text_color="white"

        ).pack(

            pady=(0,30)

        )
        self.buttons = {}

        opciones = [

            ("dashboard","📊 Dashboard"),

            ("data","📂 Gestión de Datos"),

            ("sales","💰 Ventas"),

            ("maps","🗺 Mapas"),

            ("insights","💡 Insights"),

            ("settings","⚙ Configuración")

        ]

        for key,texto in opciones:

            boton = ctk.CTkButton(

                self.sidebar,

                text=texto,

                height=45,

                corner_radius=8,

                fg_color="transparent",

                hover_color=Colors.PRIMARY,

                anchor="w",

                font=("Segoe UI",14),

                command=lambda k=key:self.show_page(k)

            )

            boton.pack(

                fill="x",

                padx=12,

                pady=4

            )

            self.buttons[key]=boton
        ctk.CTkFrame(

            self.sidebar,

            height=2,

            fg_color="#404B5A"

        ).pack(

            fill="x",

            padx=20,

            pady=25

        )
        ctk.CTkLabel(

            self.sidebar,

            text="Universidad de Lima",

            text_color="#D1D5DB",

            font=("Segoe UI",12)

        ).pack()

        ctk.CTkLabel(

            self.sidebar,

            text="Versión 1.0",

            text_color="#9CA3AF",

            font=("Segoe UI",11)

        ).pack(
            pady=(2,15)
        )
    # =====================================================
    # ACTUALIZAR BOTONES
    # =====================================================

    def update_sidebar(self, active):

        for key, boton in self.buttons.items():

            if key == active:

                boton.configure(

                    fg_color=Colors.PRIMARY

                )

            else:

                boton.configure(

                    fg_color="transparent"

                )
    # =====================================================
    # MOSTRAR PÁGINA
    # =====================================================

    def show_page(self,page):
        self.current_page = page

        nombres = {

            "dashboard":"📊 Dashboard",

            "data":"📂 Gestión de Datos",

            "sales":"💰 Ventas",

            "maps":"🗺 Mapas",

            "insights":"💡 Insights",

            "settings":"⚙ Configuración"

        }

        self.pages[page].tkraise()

        self.update_sidebar(page)

        self.lbl_title.configure(

            text=nombres[page]

        )
    # =====================================================
    # ATAJOS
    # =====================================================

    def show_dashboard(self):

        self.show_page("dashboard")


    def show_data(self):

        self.show_page("data")


    def show_sales(self):

        self.show_page("sales")


    def show_maps(self):

        self.show_page("maps")


    def show_insights(self):

        self.show_page("insights")


    def show_settings(self):

        self.show_page("settings")
# =====================================================
# RELOJ
# =====================================================

    def update_clock(self):

        from datetime import datetime

        hora = datetime.now().strftime("%d/%m/%Y   %H:%M:%S")

        self.lbl_time.configure(text=hora)

        self.after(1000, self.update_clock)
# =====================================================
# MAIN
# =====================================================

def main():

    try:

        app = PetFoodAnalytics()

        app.mainloop()

    except Exception as e:

        messagebox.showerror(
            "Error",
            str(e)
        )


if __name__ == "__main__":
    main()

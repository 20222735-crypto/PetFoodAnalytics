"""
PETFOOD ANALYTICS
data_management.py

Pantalla de Gestión de Datos
Parte 1
"""

import os
import shutil
import customtkinter as ctk
import pandas as pd

from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

from styles import Colors, Fonts


class DataManagement(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.configure(fg_color=Colors.BACKGROUND)

        self.excel_path = "BASE DATOS HERRAMIENTAS.xlsx"
        self.df = None
        self.required_columns = ["AÑO","MES_COD","MES","ZONAS","CIUDAD","TIPO TIENDA","SKU","FABRICANTE","MARCA","SUB CATEGORIA","SUB CATEGORIA RINTI","TIPO MASCOTA","EDAD","TAMAÑO MASCOTA","PRESENTACION","CONTENIDO","VENTA KILOS","VENTA SOLES","VENTA UNIDADES","CONSOLIDADO_CIUDADES"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        self.create_header()
        self.create_cards()
        self.create_information()
        self.create_buttons()
        self.create_preview()
        self.load_current_database()


    # ==================================================
    # ENCABEZADO
    # ==================================================

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            height=70
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(20,10)
        )

        header.grid_propagate(False)

        ctk.CTkLabel(
            header,
            text="📂 Gestión de Datos",
            font=Fonts.TITLE
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )
    # ==================================================
    # TARJETAS RESUMEN
    # ==================================================

    def create_cards(self):

        cards = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        cards.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(10,5)
        )

        cards.grid_columnconfigure((0,1,2), weight=1)

        self.card_records = ctk.CTkLabel(
            cards,
            text="Registros\n0",
            font=Fonts.CARD_TITLE,
            fg_color=Colors.CARD,
            corner_radius=10,
            height=80
        )

        self.card_records.grid(row=0,column=0,padx=5,sticky="ew")

        self.card_columns = ctk.CTkLabel(
            cards,
            text="Columnas\n0",
            font=Fonts.CARD_TITLE,
            fg_color=Colors.CARD,
            corner_radius=10,
            height=80
        )

        self.card_columns.grid(row=0,column=1,padx=5,sticky="ew")

        self.card_status = ctk.CTkLabel(
            cards,
            text="Estado\nEsperando",
            font=Fonts.CARD_TITLE,
            fg_color=Colors.CARD,
            corner_radius=10,
            height=80
        )

        self.card_status.grid(row=0,column=2,padx=5,sticky="ew")

    # ==================================================
    # INFORMACIÓN DEL ARCHIVO
    # ==================================================

    def create_information(self):

        info = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD
        )

        info.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=10
        )

        self.lbl_file = ctk.CTkLabel(
            info,
            text="Archivo:"
        )

        self.lbl_file.pack(
            anchor="w",
            padx=20,
            pady=(15,5)
        )

        self.lbl_records = ctk.CTkLabel(
            info,
            text="Registros:"
        )

        self.lbl_records.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        self.lbl_columns = ctk.CTkLabel(
            info,
            text="Columnas:"
        )

        self.lbl_columns.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        self.lbl_update = ctk.CTkLabel(
            info,
            text="Última actualización:"
        )

        self.lbl_update.pack(
            anchor="w",
            padx=20,
            pady=(5,15)
        )


    # ==================================================
    # CARGAR INFORMACIÓN DEL EXCEL ACTUAL
    # ==================================================

    def load_current_database(self):

        try:

            self.progress.set(0.10)
            self.update()
            self.df = pd.read_excel(self.excel_path)
            self.progress.set(0.60)
            self.update()
            self.lbl_file.configure(
                text=f"Archivo: {os.path.basename(self.excel_path)}"
            )

            self.lbl_records.configure(
                text=f"Registros: {len(self.df):,}"
            )
            self.card_records.configure(
                text=f"Registros\n{len(self.df):,}")

            self.lbl_columns.configure(
                text=f"Columnas: {len(self.df.columns)}"
            )
            self.card_columns.configure(
                text=f"Columnas\n{len(self.df.columns)}"
            )

            fecha = os.path.getmtime(self.excel_path)

            from datetime import datetime

            fecha = datetime.fromtimestamp(fecha)

            self.lbl_update.configure(
                text=f"Última actualización: {fecha.strftime('%d/%m/%Y %H:%M')}"
            )
            self.update_preview()
            self.validate_columns()
            self.progress.set(1)
            self.after(50, lambda: self.progress.set(0))
            self.card_status.configure(
                text="Estado\n✔ Válido"
                )
        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )
            self.card_status.configure(
                text="Estado\n❌ Inválido")
    # ==================================================
    # BOTONES
    # ==================================================

    def create_buttons(self):

        buttons = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        buttons.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(10,5)
        )

        self.btn_open = ctk.CTkButton(
            buttons,
            text="📂 Seleccionar nuevo Excel",
            command=self.select_excel,
            width=220
        )

        self.btn_open.pack(
            side="left",
            padx=5
        )

        self.btn_replace = ctk.CTkButton(

            buttons,
            text="💾 Reemplazar Base",
            command=self.replace_database,
            width=180
        )
        
        self.btn_excel = ctk.CTkButton(

            buttons,
            text="📊 Exportar Excel",
            command=self.export_excel,
            width=170
        )

        self.btn_excel.pack(

            side="left",

            padx=5

        )

        self.btn_csv = ctk.CTkButton(

            buttons,

            text="📄 Exportar CSV",

            command=self.export_csv,

            width=160

        )

        self.btn_csv.pack(

            side="left",

            padx=5

        )

        self.btn_replace.pack(

            side="left",

            padx=5

        )

        self.lbl_status = ctk.CTkLabel(
            buttons,
            text="Estado: Esperando archivo..."
        )

        self.lbl_status.pack(
            side="left",
            padx=20
        )
        
        self.progress = ctk.CTkProgressBar(
            buttons,
            width=250
        )

        self.progress.pack(
            side="right",
            padx=10
        )

        self.progress.set(0)


    # ==================================================
    # SELECCIONAR EXCEL
    # ==================================================

    def select_excel(self):

        archivo = filedialog.askopenfilename(

            title="Seleccionar archivo Excel",

            filetypes=[
                ("Archivos Excel","*.xlsx")
            ]

        )

        if archivo == "":
            return

        try:

            self.progress.set(0.10)
            self.update()
            self.df = pd.read_excel(archivo)
            self.progress.set(0.60)
            self.update()

            self.excel_path = archivo

            self.lbl_file.configure(
                text=f"Archivo: {os.path.basename(archivo)}"
            )

            self.lbl_records.configure(
                text=f"Registros: {len(self.df):,}"
            )

            self.lbl_columns.configure(
                text=f"Columnas: {len(self.df.columns)}"
            )

            fecha = os.path.getmtime(archivo)

            from datetime import datetime

            fecha = datetime.fromtimestamp(fecha)

            self.lbl_update.configure(
                text=f"Última actualización: {fecha.strftime('%d/%m/%Y %H:%M')}"
            )

            self.lbl_status.configure(
                text="✅ Archivo cargado correctamente"
            )
            self.update_preview()
            self.validate_columns()
            self.progress.set(1)
            self.after(500,lambda: self.progress.set(0))

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

            self.lbl_status.configure(
                text="❌ Error al cargar el archivo"
            )
            
    # ==================================================
    # VISTA PREVIA
    # ==================================================

    def create_preview(self):

        preview_frame = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD
        )

        preview_frame.grid(
            row=4,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(10,20)
        )

        ctk.CTkLabel(
            preview_frame,
            text="Vista previa del archivo",
            font=Fonts.SUBTITLE
        ).pack(
            anchor="w",
            padx=20,
            pady=(15,10)
        )

        self.table = ttk.Treeview(
            preview_frame,
            show="headings",
            height=18
        )

        self.table.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0,20)
        )
    # ==================================================
    # ACTUALIZAR VISTA PREVIA
    # ==================================================

    def update_preview(self):

        if self.df is None:
            return

        self.table.delete(*self.table.get_children())

        self.table["columns"] = list(self.df.columns)

        for columna in self.df.columns:

            self.table.heading(
                columna,
                text=columna
            )

            self.table.column(
                columna,
                width=120,
                anchor="center"
            )

        for _, fila in self.df.head(20).iterrows():

            self.table.insert(
                "",
                "end",
                values=list(fila)
            )
    # ==================================================
    # VALIDAR COLUMNAS
    # ==================================================

    def validate_columns(self):

        if self.df is None:
            return

        faltantes = []

        for columna in self.required_columns:

            if columna not in self.df.columns:

                faltantes.append(columna)

        if len(faltantes) == 0:

            self.lbl_status.configure(

                text="✅ Archivo válido",

                text_color=Colors.SUCCESS

            )

            return True

        texto = "❌ Faltan:\n\n"

        for columna in faltantes:

            texto += f"• {columna}\n"

        self.lbl_status.configure(

            text=texto,

            text_color=Colors.DANGER

        )

        return False
    # ==================================================
    # REEMPLAZAR BASE DE DATOS
    # ==================================================

    def replace_database(self):

        if self.df is None:

            messagebox.showwarning(

                "Advertencia",

                "Primero seleccione un archivo."

            )

            return

        if not self.validate_columns():

            messagebox.showerror(

                "Error",

                "El archivo no tiene la estructura correcta."

            )

            return

        respuesta = messagebox.askyesno(

            "Confirmación",

            "¿Desea reemplazar la base de datos actual?"

        )

        if not respuesta:

            return

        try:

            shutil.copy(

                self.excel_path,

                "BASE DATOS HERRAMIENTAS.xlsx"

            )

            messagebox.showinfo(

                "Correcto",

                "La base de datos fue actualizada."

            )

            self.load_current_database()

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )
    # ==================================================
    # EXPORTAR EXCEL
    # ==================================================

    def export_excel(self):

        if self.df is None:

            messagebox.showwarning(

                "Advertencia",

                "No hay datos para exportar."

            )

            return

        archivo = filedialog.asksaveasfilename(

            defaultextension=".xlsx",

            filetypes=[

                ("Excel", "*.xlsx")

            ]

        )

        if archivo == "":

            return

        try:

            self.df.to_excel(

                archivo,

                index=False

            )

            messagebox.showinfo(

                "Correcto",

                "Archivo exportado correctamente."

            )

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )
    # ==================================================
    # EXPORTAR CSV
    # ==================================================

    def export_csv(self):

        if self.df is None:

            messagebox.showwarning(

                "Advertencia",

                "No hay datos para exportar."

            )

            return

        archivo = filedialog.asksaveasfilename(

            defaultextension=".csv",

            filetypes=[

                ("CSV", "*.csv")

            ]

        )

        if archivo == "":

            return

        try:

            self.df.to_csv(

                archivo,

                index=False,

                encoding="utf-8-sig"

            )

            messagebox.showinfo(

                "Correcto",

                "Archivo exportado correctamente."

            )

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )

"""
=========================================================
PETFOOD ANALYTICS
export_utils.py

Funciones para exportar la vista actual
=========================================================
"""

import time
import pyautogui

from tkinter import filedialog
from tkinter import messagebox

from reportlab.pdfgen import canvas
from PIL import Image


# =====================================================
# EXPORTAR PNG
# =====================================================

def export_png(widget, nombre="Vista"):

    archivo = filedialog.asksaveasfilename(

        defaultextension=".png",

        initialfile=nombre,

        filetypes=[
            ("Imagen PNG", "*.png")
        ]

    )

    if archivo == "":
        return

    try:

        widget.update()

        time.sleep(0.4)

        ventana = widget.winfo_toplevel()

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

            "Vista exportada correctamente."

        )

    except Exception as e:

        messagebox.showerror(

            "Error",

            str(e)

        )


# =====================================================
# EXPORTAR PDF
# =====================================================

def export_pdf(widget, nombre="Vista"):

    archivo = filedialog.asksaveasfilename(

        defaultextension=".pdf",

        initialfile=nombre,

        filetypes=[
            ("PDF", "*.pdf")
        ]

    )

    if archivo == "":
        return

    try:

        widget.update()

        time.sleep(0.4)

        ventana = widget.winfo_toplevel()

        x = ventana.winfo_rootx()
        y = ventana.winfo_rooty()

        ancho = ventana.winfo_width()
        alto = ventana.winfo_height()

        imagen = pyautogui.screenshot(

            region=(x, y, ancho, alto)

        )

        temp = "__temp_export.png"

        imagen.save(temp)

        pdf = canvas.Canvas(archivo)

        pdf.drawImage(

            temp,

            20,

            120,

            width=550,

            preserveAspectRatio=True

        )

        pdf.save()

        messagebox.showinfo(

            "Correcto",

            "PDF exportado correctamente."

        )

    except Exception as e:

        messagebox.showerror(

            "Error",

            str(e)
        )
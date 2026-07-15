import customtkinter as ctk

from data_management import DataManagement

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.geometry("1000x700")

pantalla = DataManagement(app)
pantalla.pack(fill="both", expand=True)

app.mainloop()
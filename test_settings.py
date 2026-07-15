import customtkinter as ctk

from settings import Settings

ctk.set_appearance_mode("light")

app = ctk.CTk()

app.geometry("900x650")

Settings(app).pack(fill="both", expand=True)

app.mainloop()
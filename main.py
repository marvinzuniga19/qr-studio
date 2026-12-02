import customtkinter as ctk
from app.interface import QRStudioApp


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")

    app = QRStudioApp()
    app.mainloop()


if __name__ == "__main__":
    main()
import customtkinter as ctk

from pathlib import Path
from tkinter import filedialog, colorchooser, messagebox, PhotoImage
from PIL import Image

from app.qr_generator import QRGenerator
from app.image_handler import ImageHandler
from app.exporter import QRExporter


class QRStudioApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("QR Studio")
        self.geometry("1100x720")
        self.minsize(950, 650)

        icon_path = Path(__file__).resolve().parent.parent / "assets" / "icons" / "ico.png"
        if icon_path.exists():
            self.app_icon = PhotoImage(file=str(icon_path))
            self.iconphoto(True, self.app_icon)

        self.configure(fg_color="#101211")

        self.qr_image = None
        self.logo_image = None
        self.logo_path = None

        self.qr_color = "#D8FF3E"

        self.create_interface()

    # -----------------------------------------
    # INTERFAZ PRINCIPAL
    # -----------------------------------------

    def create_interface(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_workspace()

    # -----------------------------------------
    # SIDEBAR
    # -----------------------------------------

    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color="#171A18"
        )

        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        logo = ctk.CTkLabel(
            sidebar,
            text="QR STUDIO",
            font=("Arial", 23, "bold"),
            text_color="#D8FF3E"
        )

        logo.pack(pady=(35, 10))

        subtitle = ctk.CTkLabel(
            sidebar,
            text="QR DESIGN WORKSPACE",
            font=("Arial", 10),
            text_color="#777D78"
        )

        subtitle.pack(pady=(0, 35))

        self.sidebar_item(sidebar, "◈  Generador QR")
        self.sidebar_item(sidebar, "◉  Personalización")
        self.sidebar_item(sidebar, "▣  Exportación")

        bottom = ctk.CTkLabel(
            sidebar,
            text="VERSION 1.0.0",
            text_color="#626862",
            font=("Arial", 10)
        )

        bottom.pack(side="bottom", pady=25)

    def sidebar_item(self, parent, text):

        button = ctk.CTkButton(
            parent,
            text=text,
            anchor="w",
            height=45,
            corner_radius=8,
            fg_color="transparent",
            hover_color="#282D29",
            text_color="#D0D5D1",
            font=("Arial", 13)
        )

        button.pack(fill="x", padx=15, pady=4)

    # -----------------------------------------
    # WORKSPACE
    # -----------------------------------------

    def create_workspace(self):

        workspace = ctk.CTkFrame(
            self,
            fg_color="#101211",
            corner_radius=0
        )

        workspace.grid(row=0, column=1, sticky="nsew", padx=30, pady=25)

        workspace.grid_columnconfigure(0, weight=1)
        workspace.grid_columnconfigure(1, weight=1)

        self.create_header(workspace)
        self.create_settings_panel(workspace)
        self.create_preview_panel(workspace)

    # -----------------------------------------
    # HEADER
    # -----------------------------------------

    def create_header(self, parent):

        header = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 30)
        )

        title = ctk.CTkLabel(
            header,
            text="QR Generator",
            font=("Arial", 28, "bold"),
            text_color="#F0F3F0"
        )

        title.pack(anchor="w")

        description = ctk.CTkLabel(
            header,
            text="Create and customize your QR codes.",
            font=("Arial", 13),
            text_color="#8C948E"
        )

        description.pack(anchor="w", pady=(5, 0))

    # -----------------------------------------
    # SETTINGS
    # -----------------------------------------

    def create_settings_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color="#191E1B",
            corner_radius=15
        )

        panel.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(0, 15)
        )

        panel.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            panel,
            text="Configuration",
            font=("Arial", 19, "bold"),
            text_color="#F1F4F1"
        )

        title.pack(anchor="w", padx=22, pady=(25, 20))

        # URL

        self.create_label(panel, "URL OR TEXT")

        self.url_entry = ctk.CTkEntry(
            panel,
            placeholder_text="https://example.com",
            height=45,
            fg_color="#242A26",
            border_color="#343B36",
            text_color="white"
        )

        self.url_entry.pack(fill="x", padx=22, pady=(8, 20))

        # Logo

        self.create_label(panel, "CENTER LOGO")

        logo_button = ctk.CTkButton(
            panel,
            text="＋  Upload logo",
            height=42,
            fg_color="#242A26",
            hover_color="#303831",
            border_width=1,
            border_color="#3B453D",
            command=self.load_logo
        )

        logo_button.pack(fill="x", padx=22, pady=(8, 10))

        self.logo_label = ctk.CTkLabel(
            panel,
            text="No logo selected",
            text_color="#7F8881",
            font=("Arial", 11)
        )

        self.logo_label.pack(anchor="w", padx=22, pady=(0, 20))

        # Color

        self.create_label(panel, "QR COLOR")

        color_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        color_frame.pack(fill="x", padx=22, pady=(8, 20))

        self.color_preview = ctk.CTkButton(
            color_frame,
            text=self.qr_color,
            width=110,
            height=38,
            fg_color=self.qr_color,
            text_color="#111111",
            hover_color=self.qr_color,
            command=self.choose_color
        )

        self.color_preview.pack(side="left")

        # Circular option

        self.circular_var = ctk.BooleanVar(value=False)

        circular = ctk.CTkCheckBox(
            panel,
            text="Circular QR modules",
            variable=self.circular_var,
            text_color="#D0D6D1",
            fg_color="#D8FF3E",
            hover_color="#B9DE31"
        )

        circular.pack(anchor="w", padx=22, pady=(0, 25))

        # Generate button

        generate_button = ctk.CTkButton(
            panel,
            text="Generate QR Code  →",
            height=48,
            corner_radius=9,
            fg_color="#D8FF3E",
            hover_color="#B9DE31",
            text_color="#111511",
            font=("Arial", 14, "bold"),
            command=self.generate_qr
        )

        generate_button.pack(fill="x", padx=22, pady=(5, 25))

    def create_label(self, parent, text):

        label = ctk.CTkLabel(
            parent,
            text=text,
            font=("Arial", 11, "bold"),
            text_color="#929B94"
        )

        label.pack(anchor="w", padx=22)

    # -----------------------------------------
    # PREVIEW
    # -----------------------------------------

    def create_preview_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color="#191E1B",
            corner_radius=15
        )

        panel.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=(15, 0)
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        title = ctk.CTkLabel(
            panel,
            text="Live Preview",
            font=("Arial", 19, "bold"),
            text_color="#F1F4F1"
        )

        title.pack(anchor="w", padx=22, pady=(25, 20))

        preview_container = ctk.CTkFrame(
            panel,
            fg_color="#242A26",
            corner_radius=12
        )

        preview_container.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(0, 20)
        )

        self.preview_label = ctk.CTkLabel(
            preview_container,
            text="Your QR code will appear here",
            text_color="#747D76",
            font=("Arial", 13)
        )

        self.preview_label.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        download_button = ctk.CTkButton(
            panel,
            text="↓  Download PNG",
            height=45,
            fg_color="#2B332D",
            hover_color="#39443B",
            text_color="#D8FF3E",
            command=self.export_qr
        )

        download_button.pack(fill="x", padx=22, pady=(0, 25))

    # -----------------------------------------
    # CARGAR LOGO
    # -----------------------------------------

    def load_logo(self):

        path = filedialog.askopenfilename(
            title="Select logo",
            filetypes=[
                ("Images", "*.png *.jpg *.jpeg *.webp *.bmp")
            ]
        )

        if not path:
            return

        try:
            self.logo_image = ImageHandler.load_image(path)
            self.logo_path = path

            filename = path.split("/")[-1]

            self.logo_label.configure(
                text=f"Selected: {filename}",
                text_color="#D8FF3E"
            )

        except ValueError as error:
            messagebox.showerror("Logo error", str(error))

    # -----------------------------------------
    # COLOR
    # -----------------------------------------

    def choose_color(self):

        color = colorchooser.askcolor(
            color=self.qr_color,
            title="Choose QR color"
        )

        if color and color[1]:

            self.qr_color = color[1]

            self.color_preview.configure(
                text=self.qr_color,
                fg_color=self.qr_color,
                hover_color=self.qr_color
            )

    # -----------------------------------------
    # GENERAR QR
    # -----------------------------------------

    def generate_qr(self):

        data = self.url_entry.get().strip()

        if not data:
            messagebox.showwarning(
                "Missing information",
                "Enter a URL or text to generate the QR code."
            )
            return

        try:

            self.qr_image = QRGenerator.generate(
                data=data,
                fill_color=self.qr_color,
                back_color="#FFFFFF",
                logo=self.logo_image,
                circular=self.circular_var.get()
            )

            self.show_preview()
            self.reset_form()

        except Exception as error:

            messagebox.showerror(
                "QR generation error",
                str(error)
            )

    def reset_form(self):

        self.url_entry.delete(0, "end")

        self.logo_image = None
        self.logo_path = None
        self.logo_label.configure(
            text="No logo selected",
            text_color="#7F8881"
        )

        self.qr_color = "#D8FF3E"
        self.color_preview.configure(
            text=self.qr_color,
            fg_color=self.qr_color,
            hover_color=self.qr_color
        )

        self.circular_var.set(False)

    # -----------------------------------------
    # MOSTRAR PREVIEW
    # -----------------------------------------

    def show_preview(self):

        if self.qr_image is None:
            return

        preview = self.qr_image.copy()

        preview.thumbnail(
            (330, 330),
            Image.Resampling.LANCZOS
        )

        self.preview_photo = ctk.CTkImage(
            light_image=preview,
            dark_image=preview,
            size=preview.size
        )

        self.preview_label.configure(
            image=self.preview_photo,
            text=""
        )

    # -----------------------------------------
    # EXPORTAR
    # -----------------------------------------

    def export_qr(self):

        if self.qr_image is None:
            messagebox.showwarning(
                "No QR code",
                "Generate a QR code before exporting."
            )
            return

        path = QRExporter.save_png(self.qr_image)

        if path:
            messagebox.showinfo(
                "Export completed",
                f"QR code saved successfully:\n{path}"
            )

    # -----------------------------------------
    # ICONO DE VENTANA
    # -----------------------------------------

    def set_window_icon(self):

        try:
            icon_path = Path(__file__).resolve().parent / "assets" / "icon.png"
            icon_image = PhotoImage(file=icon_path)

            self.iconphoto(True, icon_image)

        except Exception as e:
            print(f"Error setting window icon: {e}")
from tkinter import filedialog


class QRExporter:

    @staticmethod
    def save_png(image):
        if image is None:
            return None

        path = filedialog.asksaveasfilename(
            title="Guardar código QR",
            defaultextension=".png",
            filetypes=[
                ("Imagen PNG", "*.png")
            ],
            initialfile="qr-studio.png"
        )

        if not path:
            return None

        image.save(path, format="PNG")

        return path
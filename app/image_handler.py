from PIL import Image


class ImageHandler:

    @staticmethod
    def load_image(path):
        if not path:
            return None

        try:
            image = Image.open(path)
            image = image.convert("RGBA")
            return image

        except Exception as error:
            raise ValueError(
                f"No se pudo cargar la imagen: {error}"
            )

    @staticmethod
    def resize_image(image, max_size=(500, 500)):
        if image is None:
            return None

        image = image.copy()
        image.thumbnail(max_size, Image.Resampling.LANCZOS)

        return image
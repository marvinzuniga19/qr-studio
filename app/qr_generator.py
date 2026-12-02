import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw


class QRGenerator:

    BOX_SIZE = 12
    BORDER = 4

    @staticmethod
    def generate(
        data,
        fill_color="#000000",
        back_color="#FFFFFF",
        logo=None,
        circular=False
    ):
        if not data.strip():
            raise ValueError("Introduce un enlace o texto.")

        qr = qrcode.QRCode(
            version=None,
            error_correction=ERROR_CORRECT_H,
            box_size=QRGenerator.BOX_SIZE,
            border=QRGenerator.BORDER
        )

        qr.add_data(data)
        qr.make(fit=True)

        if circular:
            qr_image = QRGenerator._generate_circular(
                qr,
                fill_color,
                back_color
            )
        else:
            qr_image = qr.make_image(
                fill_color=fill_color,
                back_color=back_color
            ).convert("RGB")

        if logo is not None:
            qr_image = QRGenerator._reserve_center_space(
                qr,
                qr_image,
                back_color
            )
            qr_image = QRGenerator.add_logo(
                qr_image,
                logo,
                back_color
            )

        return qr_image

    @staticmethod
    def _generate_circular(qr, fill_color, back_color):
        matrix = qr.get_matrix()

        modules = len(matrix)
        box = QRGenerator.BOX_SIZE

        image = Image.new(
            "RGB",
            (modules * box, modules * box),
            back_color
        )

        draw = ImageDraw.Draw(image)

        finder_regions = [
            (QRGenerator.BORDER - 1, QRGenerator.BORDER - 1),
            (modules - QRGenerator.BORDER - 7, QRGenerator.BORDER - 1),
            (QRGenerator.BORDER - 1, modules - QRGenerator.BORDER - 7)
        ]

        for row in range(modules):
            for col in range(modules):

                if not matrix[row][col]:
                    continue

                x = col * box
                y = row * box

                is_finder = any(
                    fx <= col < fx + 9 and
                    fy <= row < fy + 9
                    for fx, fy in finder_regions
                )

                if is_finder:
                    draw.rectangle(
                        (x, y, x + box - 1, y + box - 1),
                        fill=fill_color
                    )
                else:
                    margin = 2

                    draw.ellipse(
                        (
                            x + margin,
                            y + margin,
                            x + box - margin - 1,
                            y + box - margin - 1
                        ),
                        fill=fill_color
                    )

        return image

    @staticmethod
    def _reserve_center_space(qr, qr_image, back_color):
        """Clear a module-aligned square in the QR center for the logo."""
        width, height = qr_image.size
        modules = len(qr.get_matrix())

        reserved_modules = 11
        if modules < 25:
            reserved_modules = 9

        box = QRGenerator.BOX_SIZE
        reserved_size = reserved_modules * box

        left = (width - reserved_size) // 2
        top = (height - reserved_size) // 2

        image = qr_image.convert("RGBA")
        draw = ImageDraw.Draw(image)
        draw.rectangle(
            (left, top, left + reserved_size, top + reserved_size),
            fill=back_color
        )
        return image

    @staticmethod
    def add_logo(qr_image, logo, back_color="#FFFFFF"):
        qr_image = qr_image.convert("RGBA")
        logo = logo.convert("RGBA")

        width, height = qr_image.size

        # The circular logo stays inside the reserved module area.
        logo_size = max(48, int(width * 0.14))
        padding = max(10, int(width * 0.012))
        ring_size = logo_size + padding * 2

        logo.thumbnail(
            (logo_size, logo_size),
            Image.Resampling.LANCZOS
        )

        logo_canvas = Image.new("RGBA", (logo_size, logo_size), (0, 0, 0, 0))
        logo_position = (
            (logo_size - logo.width) // 2,
            (logo_size - logo.height) // 2
        )
        logo_canvas.alpha_composite(logo, logo_position)

        logo_mask = Image.new("L", (logo_size, logo_size), 0)
        ImageDraw.Draw(logo_mask).ellipse(
            (0, 0, logo_size - 1, logo_size - 1),
            fill=255
        )
        logo_canvas.putalpha(logo_mask)

        ring = Image.new("RGBA", (ring_size, ring_size), (0, 0, 0, 0))
        ring_mask = Image.new("L", (ring_size, ring_size), 0)
        ImageDraw.Draw(ring_mask).ellipse(
            (0, 0, ring_size - 1, ring_size - 1),
            fill=255
        )

        white_ring = Image.new("RGBA", (ring_size, ring_size), back_color)
        white_ring.putalpha(ring_mask)
        ring.alpha_composite(white_ring)

        ring_logo_position = (
            (ring_size - logo_canvas.width) // 2,
            (ring_size - logo_canvas.height) // 2
        )
        ring.alpha_composite(logo_canvas, ring_logo_position)

        x = (width - ring_size) // 2
        y = (height - ring_size) // 2

        qr_image.alpha_composite(ring, (x, y))
        return qr_image.convert("RGB")
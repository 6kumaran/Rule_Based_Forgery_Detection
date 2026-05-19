from PIL import Image
from PIL.ExifTags import TAGS


def analyze_exif(image_path):

    exif_data = {}

    metadata_flags = []

    metadata_score = 0

    try:

        image = Image.open(image_path)

        exif = image._getexif()

        if exif is not None:

            for tag, value in exif.items():

                decoded = TAGS.get(tag, tag)

                exif_data[decoded] = value

        # =========================
        # SOFTWARE DETECTION
        # =========================

        software = str(
            exif_data.get("Software", "")
        ).lower()

        suspicious_tools = [
            "photoshop",
            "gimp",
            "canva",
            "snapseed",
            "lightroom",
            "pixlr"
        ]

        for tool in suspicious_tools:

            if tool in software:

                metadata_flags.append(
                    f"Editing software detected: {tool}"
                )

                metadata_score += 15

        

        # =========================
        # EMPTY METADATA
        # =========================

        if len(exif_data) == 0:

            pass

    except Exception:

        metadata_flags.append(
            "EXIF extraction failed"
        )

    return {

        "metadata_score":
            min(metadata_score, 100),

        "metadata_flags":
            metadata_flags,

        "exif_data":
            exif_data
    }
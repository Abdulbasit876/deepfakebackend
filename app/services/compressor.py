from PIL import Image
import io

class MediaCompressor:
    @staticmethod
    def compress_image_bytes(file_bytes, max_quality=85):
        try:
            img = Image.open(io.BytesIO(file_bytes))
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            output_stream = io.BytesIO()
            img.save(output_stream, format="JPEG", quality=max_quality, optimize=True)
            return output_stream.getvalue()
        except Exception as e:
            print(f"Compression system bypassed: {str(e)}")
            return file_bytes
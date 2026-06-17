import base64

def validate_base64_image(base64_string):
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    try:
        base64.b64decode(base64_string)
        return True
    except Exception:
        return False
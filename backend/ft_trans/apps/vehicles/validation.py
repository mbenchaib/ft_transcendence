from django.conf import settings
from rest_framework.exceptions import ValidationError

# first bytes ("magic numbers") of each accepted format -> (MIME type, extension on disk)
SIGNATURES = [
    (b'\xff\xd8\xff', ('image/jpeg', '.jpg')),
    (b'\x89PNG\r\n\x1a\n', ('image/png', '.png')),
    (b'%PDF-', ('application/pdf', '.pdf')),
]


def detect(head):
    for signature, result in SIGNATURES:
        if head.startswith(signature):
            return result
    if head[:4] == b'RIFF' and head[8:12] == b'WEBP':
        return 'image/webp', '.webp'
    return None


# the type comes from the content, never from the file name. returns (mime_type, extension)
def check_upload(upload):
    limit = settings.VEHICLE_DOCUMENT_MAX_SIZE
    if upload.size == 0:
        raise ValidationError({'file': 'The file is empty.'})
    if upload.size > limit:
        raise ValidationError({'file': f'The file is too large: {limit // (1024 * 1024)} MB maximum.'})
    upload.seek(0)
    head = upload.read(16)
    upload.seek(0)
    detected = detect(head)
    if detected is None:
        raise ValidationError({'file': 'Unsupported file type: send a JPEG, PNG or WebP image, or a PDF.'})
    return detected

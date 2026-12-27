import os
from django.conf import settings

def course_image_path(course_id, filename):
    return os.path.join(settings.MEDIA_ROOT, f"course_{course_id}", filename)
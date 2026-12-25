from pathlib import Path

import cv2
import numpy as np

PHOTO = Path(__file__).with_name("background.jpg")


def load(width, height):
    """Фото RGB, обрезанное под нужный размер, или None."""
    if not PHOTO.exists():
        return None
    # fromfile + imdecode работают и с русскими буквами в пути
    image = cv2.imdecode(np.fromfile(PHOTO, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None
    k = max(width / image.shape[1], height / image.shape[0])
    image = cv2.resize(image, None, fx=k, fy=k)
    y, x = (image.shape[0] - height) // 2, (image.shape[1] - width) // 2
    crop = image[max(y, 0):max(y, 0) + height, max(x, 0):max(x, 0) + width]
    return cv2.cvtColor(cv2.resize(crop, (width, height)), cv2.COLOR_BGR2RGB)
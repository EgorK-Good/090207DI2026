import os
import shutil

import config

try:
    from PIL import Image, ImageDraw, ImageFont

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def ensure_placeholder():
    os.makedirs(config.IMAGES_DIR, exist_ok=True)
    if os.path.exists(config.PLACEHOLDER_IMAGE):
        return
    if not HAS_PIL:
        return
    image = Image.new("RGB", (config.IMAGE_WIDTH, config.IMAGE_HEIGHT), "#E8E8E8")
    draw = ImageDraw.Draw(image)
    draw.rectangle(
        [10, 10, config.IMAGE_WIDTH - 10, config.IMAGE_HEIGHT - 10],
        outline="#AAAAAA",
        width=2,
    )
    draw.text((70, 90), "Нет фото", fill="#666666")
    image.save(config.PLACEHOLDER_IMAGE)


def get_image_path(stored_path):
    if stored_path and os.path.isfile(stored_path):
        return stored_path
    if os.path.isfile(config.PLACEHOLDER_IMAGE):
        return config.PLACEHOLDER_IMAGE
    return None


def save_product_image(source_path, product_id):
    os.makedirs(config.PRODUCTS_IMAGES_DIR, exist_ok=True)
    extension = os.path.splitext(source_path)[1].lower()
    if extension not in (".png", ".jpg", ".jpeg", ".gif", ".bmp"):
        extension = ".png"
    target_path = os.path.join(
        config.PRODUCTS_IMAGES_DIR,
        f"product_{product_id}{extension}",
    )
    if not HAS_PIL:
        shutil.copy2(source_path, target_path)
        return target_path
    image = Image.open(source_path)
    image = image.convert("RGB")
    image.thumbnail((config.IMAGE_WIDTH, config.IMAGE_HEIGHT), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (config.IMAGE_WIDTH, config.IMAGE_HEIGHT), "#FFFFFF")
    offset_x = (config.IMAGE_WIDTH - image.width) // 2
    offset_y = (config.IMAGE_HEIGHT - image.height) // 2
    canvas.paste(image, (offset_x, offset_y))
    canvas.save(target_path, quality=90)
    return target_path


def delete_image_file(path):
    if not path:
        return
    if path == config.PLACEHOLDER_IMAGE:
        return
    if os.path.isfile(path):
        os.remove(path)

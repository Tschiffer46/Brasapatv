#!/usr/bin/env python3
"""Draws the tvOS icon layers and top shelf images from a still of the fire.

tvOS refuses a build without a layered icon (two layers or more) and both top
shelf sizes. Usage: make-assets.py still.png
"""
import json, os, sys
import cv2
import numpy as np

still = cv2.imread(sys.argv[1]).astype(np.float32) / 255
out = os.path.join(os.path.dirname(__file__), '../ios/Brasa/Assets.xcassets')
INFO = {'info': {'author': 'xcode', 'version': 1}}


def write(path, data):
    os.makedirs(path, exist_ok=True)
    json.dump({**data, **INFO}, open(os.path.join(path, 'Contents.json'), 'w'), indent=2)


def crop(cx, cy, w, ratio):
    h = w / ratio
    H, W = still.shape[:2]
    x, y = min(max(cx - w / 2, 0), W - w), min(max(cy - h / 2, 0), H - h)
    return still[int(y):int(y + h), int(x):int(x + w)]


def fit(img, w, h):
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if img.shape[1] > w else cv2.INTER_CUBIC)


def save(path, img):
    cv2.imwrite(path, (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def layers(w, h):
    base = fit(crop(1500, 1420, 1900, w / h), w, h)
    # Flames alone, on a transparent layer in front, give the icon its depth
    # when the remote is moved.
    lum = base @ np.float32([.1, .5, .4])
    alpha = np.clip((lum - .55) / .3, 0, 1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), max(w / 500, .6))
    return np.dstack([base, alpha]), base


brand = os.path.join(out, 'App Icon & Top Shelf Image.brandassets')
write(out, {})
assets = []
for name, role, w, h, scales in [
    ('App Icon - App Store', 'primary-app-icon', 1280, 768, [1]),
    ('App Icon', 'primary-app-icon', 400, 240, [1, 2]),
]:
    stack = os.path.join(brand, name + '.imagestack')
    write(stack, {'layers': [{'filename': 'Front.imagestacklayer'}, {'filename': 'Back.imagestacklayer'}]})
    for layer in ('Front', 'Back'):
        d = os.path.join(stack, layer + '.imagestacklayer')
        write(d, {})
        images = []
        for s in scales:
            front, back = layers(w * s, h * s)
            f = f'{layer.lower()}@{s}x.png'
            os.makedirs(os.path.join(d, 'Content.imageset'), exist_ok=True)
            save(os.path.join(d, 'Content.imageset', f), front if layer == 'Front' else back)
            images.append({'filename': f, 'idiom': 'tv', **({'scale': f'{s}x'} if len(scales) > 1 else {})})
        write(os.path.join(d, 'Content.imageset'), {'images': images})
    assets.append({'filename': name + '.imagestack', 'idiom': 'tv', 'role': role, 'size': f'{w}x{h}'})
for name, role, w, h in [
    ('Top Shelf Image Wide', 'top-shelf-image-wide', 2320, 720),
    ('Top Shelf Image', 'top-shelf-image', 1920, 720),
]:
    d = os.path.join(brand, name + '.imageset')
    os.makedirs(d, exist_ok=True)
    images = []
    for s in (1, 2):
        f = f'shelf@{s}x.png'
        save(os.path.join(d, f), fit(crop(1700, 1300, 3400, w / h), w * s, h * s))
        images.append({'filename': f, 'idiom': 'tv', 'scale': f'{s}x'})
    write(d, {'images': images})
    assets.append({'filename': name + '.imageset', 'idiom': 'tv', 'role': role, 'size': f'{w}x{h}'})
write(brand, {'assets': assets})

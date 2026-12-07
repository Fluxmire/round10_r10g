"""F1y: a render-only pose check (no model call). The module is rendered once from 24 cameras around it plus the judge's
four front cameras; its outlines are compared with the photo's outline (bbox-normalised IoU). Only a gross gap fires:
- roll: the photo's object is turned in the picture plane (a knife or tongs lying diagonally, built level);
- camera: the photo matches the model seen level from its side or back (at least 60 degrees from the front), not from the
  front. Matches from the 30-degree-above ring never fire (round-8 check: all of those were photos taken from above).
The result is a measured, photo-matched instruction for the next rewrite: one rigid rotation of the whole object on the
root. Camera height (a photo taken from above or below) never fires: tilting toward a camera is not photo-matched pose.

Measured on round-8 official modules (scratchpad pose128): outline IoU in general does not predict duels (r = +0.06 on
500), but a gap >= 0.25 does (the side with it went 0/1/3 and 1/5/7 against the side without it).

Renderer convention (render-service-js render-pool.js): camera at (r cos(phi) sin(theta), -r sin(phi), r cos(phi) cos(theta)),
looking at the origin, up = +Y. theta = 0, phi = 0 looks from +Z; theta = 90 looks from +X; phi = -30 looks from above.
From the front camera, image right = +X and image up = +Y, so a three.js rotation.z > 0 turns the object counter-clockwise
in the front view.
"""
from __future__ import annotations

import io
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image
from witness_client import RenderOptions

THETAS = tuple(float(t) for t in range(0, 360, 30))
PHIS = (0.0, -30.0)
JUDGE = ((30.0, 0.0), (330.0, 0.0), (0.0, 15.0), (0.0, -30.0))  # FRONT_JUDGE's cameras
SIZE = 96
VIEWS = RenderOptions(thetas=tuple(t for p in PHIS for t in THETAS) + tuple(t for t, _ in JUDGE),
                      phis=tuple(p for p in PHIS for t in THETAS) + tuple(p for _, p in JUDGE),
                      img_size=SIZE, gap=0, bg_color="ffffff", lighting="neutral")
AROUND = len(THETAS) * len(PHIS)  # tiles 0..23 go around the object; 24..27 are the judge's cameras
ROLLS = tuple(a for a in range(-75, 76, 15) if a)
GAP = 0.25
BEST = 0.5
FRONT_YAW = 60.0  # a camera match nearer the front than this is camera height, not pose: never fires
ELONGATED = 1.8  # principal-axis ratio above which the outline's long axis is used to word and size the roll


@dataclass
class Finding:
    kind: str  # "roll" or "camera"
    judge_iou: float
    best_iou: float
    angle: float  # roll: rotation.z to add, degrees, counter-clockwise from the front; camera: rotation.y to add, degrees
    text: str
    theta: float = 0.0
    phi: float = 0.0
    photo_axis: float | None = None
    model_axis: float | None = None


def norm(mask: np.ndarray, n: int = 64) -> np.ndarray | None:
    ys, xs = np.nonzero(mask)
    if len(ys) < 15:
        return None
    m = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape
    side = max(h, w)
    pad = np.zeros((side, side), bool)
    pad[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = m
    return np.asarray(Image.fromarray(pad.astype(np.uint8) * 255).resize((n, n), Image.BILINEAR)) > 127


def iou(a: np.ndarray | None, b: np.ndarray | None) -> float:
    if a is None or b is None:
        return 0.0
    return float((a & b).sum() / max(1, (a | b).sum()))


def photo_mask(image: bytes) -> np.ndarray | None:
    """Foreground = colour distance > 30 from the median border colour; None when that is not a plausible object."""
    a = np.asarray(Image.open(io.BytesIO(image)).convert("RGB")).astype(float)
    border = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    mask = np.sqrt(((a - np.median(border, 0)) ** 2).sum(2)) > 30
    return mask if 0.02 < mask.mean() < 0.85 else None


def tiles(grid: bytes, count: int = AROUND + len(JUDGE), size: int = SIZE) -> list[np.ndarray] | None:
    a = np.asarray(Image.open(io.BytesIO(grid)).convert("RGB")).astype(int)
    cols = math.ceil(math.sqrt(count))
    if a.shape[0] < math.ceil(count / cols) * size or a.shape[1] < cols * size:
        return None
    out = []
    for i in range(count):
        r, c = divmod(i, cols)
        out.append((a[r * size:(r + 1) * size, c * size:(c + 1) * size] < 240).any(2))
    return out


def axis(mask: np.ndarray) -> tuple[float, float] | None:
    """Long-axis angle in degrees (-90, 90], counter-clockwise from image right with image up positive, and the ratio of
    the long to the short axis."""
    ys, xs = np.nonzero(mask)
    if len(xs) < 15:
        return None
    x = xs - xs.mean()
    y = -(ys - ys.mean())
    cov = np.cov(np.stack([x, y]))
    values, vectors = np.linalg.eigh(cov)
    major = vectors[:, 1]
    angle = math.degrees(math.atan2(major[1], major[0]))
    angle = (angle + 90.0) % 180.0 - 90.0
    if angle <= -90.0:
        angle += 180.0
    ratio = math.sqrt(values[1] / max(values[0], 1e-9))
    return angle, ratio


def rolled(mask: np.ndarray, angle: float) -> np.ndarray | None:
    image = Image.fromarray(mask.astype(np.uint8) * 255)
    return norm(np.asarray(image.rotate(angle, expand=True, resample=Image.BILINEAR)) > 127)


def wrap90(angle: float) -> float:
    return (angle + 90.0) % 180.0 - 90.0


def words(angle: float) -> str:
    if abs(angle) < 10:
        return "lies level (left to right)"
    if abs(angle) > 80:
        return "stands upright"
    rise = "rises" if angle > 0 else "falls"
    return f"{rise} about {round(abs(angle) / 5) * 5:.0f} degrees from left to right" + (
        " (lower-left to upper-right)" if angle > 0 else " (upper-left to lower-right)")


def check(image: bytes, grid: bytes) -> Finding | None:
    photo = photo_mask(image)
    shots = tiles(grid)
    if photo is None or shots is None:
        return None
    target = norm(photo)
    normed = [norm(m) for m in shots]
    judge = normed[AROUND:]
    if target is None or any(m is None for m in judge):
        return None
    j = float(np.mean([iou(target, m) for m in judge]))
    around = [iou(target, m) for m in normed[:AROUND]]
    angles = list(ROLLS)
    p, f = axis(photo), axis(shots[0])
    if p is not None and f is not None and p[1] >= ELONGATED and f[1] >= ELONGATED:
        measured = -wrap90(p[0] - f[0])  # the moments' own angle, between the 15-degree grid steps
        if 7.5 <= abs(measured) <= 82.5:
            angles.append(round(measured, 1))
    rolls = {a: float(np.mean([iou(rolled(photo, a), m) for m in judge])) for a in angles}
    found: list[Finding] = []
    roll_at = max(rolls, key=rolls.get)
    if rolls[roll_at] - j >= GAP and rolls[roll_at] >= BEST:
        found.append(_roll(photo, shots[0], j, rolls[roll_at], roll_at))
    level = around[:len(THETAS)]  # phi = 0 only: a match from above is camera height (a photo from above), not pose
    cam = int(np.argmax(level))
    theta, phi = THETAS[cam % len(THETAS)], PHIS[cam // len(THETAS)]
    off_front = min(theta, 360.0 - theta)
    if level[cam] - j >= GAP and level[cam] >= BEST and off_front >= FRONT_YAW:
        found.append(_camera(j, level[cam], theta, phi))
    return max(found, key=lambda f: f.best_iou) if found else None


def _roll(photo: np.ndarray, front: np.ndarray, j: float, best: float, roll_at: float) -> Finding:
    # rotating the photo's outline by roll_at (PIL: counter-clockwise) matches the model, so the model has to turn by
    # -roll_at (counter-clockwise from the front) to match the photo
    turn = -float(roll_at)
    p, m = axis(photo), axis(front)
    photo_axis = model_axis = None
    if p is not None and m is not None and p[1] >= ELONGATED and m[1] >= ELONGATED:
        photo_axis, model_axis = p[0], m[0]
        measured = wrap90(photo_axis - model_axis)
        if abs(measured - turn) <= 25:
            turn = measured
    sense = "counter-clockwise" if turn > 0 else "clockwise"
    shape = ""
    if photo_axis is not None and model_axis is not None:
        shape = (f" In the photo its long axis {words(photo_axis)}; in your module, seen from the front, it "
                 f"{words(model_axis)}.")
    text = ("\n\nPose check (measured from outlines, photo against your module from the judge's front cameras): the object "
            f"in the photo is turned in the picture plane relative to your module.{shape} Turn the whole object about Z by "
            f"about {abs(turn):.0f} degrees {sense} as seen from the front (+Z) camera, i.e. add rotation.z = "
            f"{math.radians(turn):+.2f} on the root group, so it lies at the same angle as in the photo. This is one rigid "
            "rotation of the whole object on the root (uniform scale only, no per-part changes for it); keep every part, "
            "proportion and color as it is. This overrides any instruction to keep the pose.")
    return Finding("roll", j, best, turn, text, photo_axis=photo_axis, model_axis=model_axis)


def _camera(j: float, best: float, theta: float, phi: float) -> Finding:
    turn = -theta if theta <= 180 else 360.0 - theta  # rotation.y that brings the camera-facing side to +Z
    if theta == 180:
        side = "its back (-Z side)"
    else:
        side = "its +X side" if theta < 180 else "its -X side"
    height = "" if phi == 0 else ", from slightly above"
    text = ("\n\nPose check (measured from outlines, photo against your module): the photo's outline matches your module "
            f"seen from {side} (a camera {theta:.0f} degrees around{height}), not from the judge's front cameras. So the "
            f"side the photo shows does not face +Z. Turn the whole object about Y by about {abs(turn):.0f} degrees, i.e. "
            f"add rotation.y = {math.radians(turn):+.2f} on the root group, so that side faces the front (+Z) camera. This "
            "is one rigid rotation of the whole object on the root (uniform scale only); keep every part, proportion and "
            "color as it is. This overrides any instruction to keep the pose.")
    return Finding("camera", j, best, turn, text, theta=theta, phi=phi)

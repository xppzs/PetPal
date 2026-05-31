"""
PetPal Pixel Art Sprite Sheet Generator

Generates 64x64 pixel art sprite sheets for desktop pet characters,
inspired by the line-dog (线条小狗/Maltese) art style.

Usage:
    python scripts/generate_sprites.py

Output:
    public/sprites/maltese.png
    public/sprites/golden.png
"""

import sys
import os
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("Pillow is required: pip install Pillow")
    sys.exit(1)


# ============================================================================
# Constants
# ============================================================================

FRAME_SIZE = 64
DISPLAY_SCALE = 2  # 2x upscale for display (128x128)

ANIMATIONS = {
    "idle":    {"frames": 4, "row": 0},
    "walk":    {"frames": 6, "row": 1},
    "sit":     {"frames": 3, "row": 2},
    "speak":   {"frames": 4, "row": 3},
    "happy":   {"frames": 6, "row": 4},
    "sad":     {"frames": 4, "row": 5},
    "sleep":   {"frames": 4, "row": 6},
    "stretch": {"frames": 4, "row": 7},
    "wag":     {"frames": 4, "row": 8},
}

MAX_FRAMES = 6
NUM_ROWS = len(ANIMATIONS)
SHEET_W = MAX_FRAMES * FRAME_SIZE  # 384
SHEET_H = NUM_ROWS * FRAME_SIZE    # 576


# ============================================================================
# Drawing Helpers
# ============================================================================

def px(draw, x, y, color):
    """Draw a single pixel."""
    draw.point((int(x), int(y)), fill=color)


def rect(draw, x, y, w, h, color):
    """Draw a filled rectangle."""
    draw.rectangle([int(x), int(y), int(x + w - 1), int(y + h - 1)], fill=color)


def circle_fill(draw, cx, cy, r, color):
    """Draw a filled circle."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def ellipse_fill(draw, cx, cy, rx, ry, color):
    """Draw a filled ellipse."""
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)


def circle_outline(draw, cx, cy, r, color):
    """Draw a circle outline (1px)."""
    draw.ellipse([cx - r, cy - ry, cx + r, cy + ry], outline=color)


# ============================================================================
# Base Dog Sprite
# ============================================================================

class DogSprite:
    """Base class for generating dog pixel art sprites."""

    def __init__(self, palette: dict):
        self.p = palette

    # -- Override these for breed-specific features --

    def draw_ears(self, draw, cx, head_cy, head_rx, head_ry, variant="normal"):
        raise NotImplementedError

    def draw_accessory(self, draw, cx, head_cy):
        pass  # Optional: bow, collar, etc.

    def draw_tail(self, draw, body_cx, body_cy, body_rx, offset=0):
        pass  # Optional: visible tail

    def get_nose_color(self):
        return self.p["nose"]

    def get_mouth_color(self):
        return self.p["mouth"]

    # -- Shared Drawing Methods --

    def draw_head(self, draw, cx, cy, rx, ry):
        """Draw the round head with outline."""
        # Outline
        ellipse_fill(draw, cx, cy, rx + 1, ry + 1, self.p["outline"])
        # Fill
        ellipse_fill(draw, cx, cy, rx, ry, self.p["body"])

    def draw_body(self, draw, cx, cy, rx, ry):
        """Draw the oval body with outline."""
        ellipse_fill(draw, cx, cy, rx + 1, ry + 1, self.p["outline"])
        ellipse_fill(draw, cx, cy, rx, ry, self.p["body"])

    def draw_face(self, draw, cx, cy, eye_open=True, mouth_open=False,
                  eye_dy=0, mouth_dy=0):
        """Draw eyes, nose, mouth on the head."""
        # Eyes (8px apart, centered on face)
        if eye_open:
            rect(draw, cx - 6, cy + eye_dy - 1, 3, 3, self.p["eye"])
            rect(draw, cx + 3, cy + eye_dy - 1, 3, 3, self.p["eye"])
            # Eye highlights (1px white dot)
            px(draw, cx - 5, cy + eye_dy - 1, "#FFFFFF")
            px(draw, cx + 4, cy + eye_dy - 1, "#FFFFFF")
        else:
            # Closed eyes - horizontal lines
            rect(draw, cx - 7, cy + eye_dy, 5, 1, self.p["eye"])
            rect(draw, cx + 2, cy + eye_dy, 5, 1, self.p["eye"])

        # Nose
        rect(draw, cx - 1, cy + 4 + mouth_dy, 3, 2, self.get_nose_color())

        # Mouth
        if mouth_open:
            rect(draw, cx - 2, cy + 7 + mouth_dy, 5, 3, self.get_mouth_color())
            # Tongue
            if "tongue" in self.p:
                rect(draw, cx - 1, cy + 8 + mouth_dy, 3, 2, self.p["tongue"])
        else:
            # Small smile line
            rect(draw, cx - 1, cy + 7 + mouth_dy, 3, 1, self.get_mouth_color())

    def draw_legs_standing(self, draw, cx, body_bottom_y):
        """Draw 4 legs in standing pose."""
        leg_w, leg_h = 5, 7
        gap = 12
        ly = body_bottom_y - 1
        # Left front leg
        rect(draw, cx - gap - leg_w // 2, ly, leg_w, leg_h, self.p["outline"])
        rect(draw, cx - gap - leg_w // 2 + 1, ly, leg_w - 2, leg_h - 1, self.p["body"])
        # Right front leg
        rect(draw, cx + gap - leg_w // 2, ly, leg_w, leg_h, self.p["outline"])
        rect(draw, cx + gap - leg_w // 2 + 1, ly, leg_w - 2, leg_h - 1, self.p["body"])
        # Paw pads
        rect(draw, cx - gap - leg_w // 2 + 1, ly + leg_h - 2, leg_w - 2, 2, self.p["paw"])
        rect(draw, cx + gap - leg_w // 2 + 1, ly + leg_h - 2, leg_w - 2, 2, self.p["paw"])

    def draw_legs_sitting(self, draw, cx, body_bottom_y):
        """Draw legs tucked in sitting pose."""
        leg_w, leg_h = 6, 4
        gap = 10
        ly = body_bottom_y - 2
        # Left paw
        rect(draw, cx - gap - leg_w // 2, ly, leg_w, leg_h, self.p["outline"])
        rect(draw, cx - gap - leg_w // 2 + 1, ly, leg_w - 2, leg_h - 1, self.p["body"])
        rect(draw, cx - gap - leg_w // 2 + 1, ly + leg_h - 2, leg_w - 2, 2, self.p["paw"])
        # Right paw
        rect(draw, cx + gap - leg_w // 2, ly, leg_w, leg_h, self.p["outline"])
        rect(draw, cx + gap - leg_w // 2 + 1, ly, leg_w - 2, leg_h - 1, self.p["body"])
        rect(draw, cx + gap - leg_w // 2 + 1, ly + leg_h - 2, leg_w - 2, 2, self.p["paw"])

    def draw_legs_walk(self, draw, cx, body_bottom_y, phase):
        """Draw legs in walk cycle. Phase 0-5."""
        leg_w, leg_h = 5, 7
        gap = 12
        ly = body_bottom_y - 1

        # Leg offsets based on walk phase
        offsets = [
            (0, -3, 0, 3),   # phase 0: left forward, right back
            (-1, -2, 1, 2),  # phase 1
            (-2, 0, 2, 0),   # phase 2
            (-3, 0, 3, 0),   # phase 3: left back, right forward
            (-2, 1, 2, -1),  # phase 4
            (0, 2, 0, -2),   # phase 5
        ]
        lo = offsets[phase % len(offsets)]

        # Left leg
        lx = cx - gap + lo[0]
        rect(draw, lx - leg_w // 2, ly, leg_w, leg_h + lo[1], self.p["outline"])
        rect(draw, lx - leg_w // 2 + 1, ly, leg_w - 2, leg_h + lo[1] - 1, self.p["body"])
        rect(draw, lx - leg_w // 2 + 1, ly + leg_h + lo[1] - 2, leg_w - 2, 2, self.p["paw"])

        # Right leg
        rx = cx + gap + lo[2]
        rect(draw, rx - leg_w // 2, ly, leg_w, leg_h + lo[3], self.p["outline"])
        rect(draw, rx - leg_w // 2 + 1, ly, leg_w - 2, leg_h + lo[3] - 1, self.p["body"])
        rect(draw, rx - leg_w // 2 + 1, ly + leg_h + lo[3] - 2, leg_w - 2, 2, self.p["paw"])

    def draw_sparkles(self, draw, cx, cy, frame):
        """Draw sparkle effects for happy animation."""
        sparkle_color = self.p.get("sparkle", "#FFD700")
        offsets = [
            [(-20, -18), (18, -14), (-14, 12), (22, 8)],
            [(-16, -22), (22, -10), (-20, 8), (16, 14)],
            [(-22, -12), (14, -20), (-10, 16), (20, 4)],
            [(-18, -16), (20, -16), (-16, 10), (18, 10)],
            [(-14, -20), (16, -12), (-22, 6), (14, 16)],
            [(-20, -14), (22, -18), (-12, 14), (20, 6)],
        ]
        pts = offsets[frame % len(offsets)]
        for dx, dy in pts:
            x, y = cx + dx, cy + dy
            # 3px cross sparkle
            px(draw, x, y, sparkle_color)
            px(draw, x - 1, y, sparkle_color)
            px(draw, x + 1, y, sparkle_color)
            px(draw, x, y - 1, sparkle_color)
            px(draw, x, y + 1, sparkle_color)

    def draw_zzz(self, draw, cx, cy, frame):
        """Draw ZZZ sleep indicators."""
        z_color = self.p.get("zzz", "#8888CC")
        base_x = cx + 16
        base_y = cy - 16 - (frame * 2)
        sizes = [3, 4, 5]
        for i, size in enumerate(sizes):
            x = base_x + i * 5
            y = base_y - i * 6
            # Simple Z shape
            rect(draw, x, y, size, 1, z_color)
            px(draw, x + size - 2, y + 1, z_color)
            px(draw, x + 1, y + 2, z_color)
            rect(draw, x, y + 3, size, 1, z_color)

    # -- Frame Generation --

    def make_frame(self, draw_func) -> Image.Image:
        """Create a 64x64 frame using a drawing function."""
        img = Image.new("RGBA", (FRAME_SIZE, FRAME_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw_func(draw)
        return img

    def generate_frames(self, anim_name: str) -> list[Image.Image]:
        """Generate all frames for a given animation."""
        config = ANIMATIONS[anim_name]
        num_frames = config["frames"]
        frames = []

        for i in range(num_frames):
            t = i / max(num_frames - 1, 1)  # 0.0 to 1.0
            frame_idx = i

            if anim_name == "idle":
                frames.append(self._frame_idle(frame_idx))
            elif anim_name == "walk":
                frames.append(self._frame_walk(frame_idx))
            elif anim_name == "sit":
                frames.append(self._frame_sit(frame_idx))
            elif anim_name == "speak":
                frames.append(self._frame_speak(frame_idx))
            elif anim_name == "happy":
                frames.append(self._frame_happy(frame_idx))
            elif anim_name == "sad":
                frames.append(self._frame_sad(frame_idx))
            elif anim_name == "sleep":
                frames.append(self._frame_sleep(frame_idx))
            elif anim_name == "stretch":
                frames.append(self._frame_stretch(frame_idx))
            elif anim_name == "wag":
                frames.append(self._frame_wag(frame_idx))

        return frames

    # -- Animation Frames (override for breed-specific tweaks) --

    def _frame_idle(self, frame):
        bob = [0, -1, 0, 1][frame % 4]
        blink = frame == 2

        def draw(d):
            cx, hcy = 32, 24 + bob
            bcy = 42 + bob
            self.draw_body(d, cx, bcy, 13, 9)
            self.draw_legs_standing(d, cx, bcy + 9)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12)
            self.draw_face(d, cx, hcy, eye_open=not blink)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 13, bcy)

        return self.make_frame(draw)

    def _frame_walk(self, frame):
        bob = [0, -1, 0, 1, 0, -1][frame % 6]

        def draw(d):
            cx, hcy = 32, 24 + bob
            bcy = 42 + bob
            self.draw_body(d, cx, bcy, 13, 9)
            self.draw_legs_walk(d, cx, bcy + 9, frame)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12, variant="walk")
            self.draw_face(d, cx, hcy)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 13, bcy)

        return self.make_frame(draw)

    def _frame_sit(self, frame):
        # Frames: 0=transitioning, 1=almost sitting, 2=fully sitting
        offsets = [0, 2, 4]
        dy = offsets[min(frame, 2)]

        def draw(d):
            cx, hcy = 32, 24 + dy
            bcy = 44 + dy
            self.draw_body(d, cx, bcy, 14, 8)  # Slightly wider when sitting
            self.draw_legs_sitting(d, cx, bcy + 8)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12)
            self.draw_face(d, cx, hcy)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 14, bcy)

        return self.make_frame(draw)

    def _frame_speak(self, frame):
        bob = [0, -1, 0, 0][frame % 4]
        mouth_open = frame in [0, 2]

        def draw(d):
            cx, hcy = 32, 24 + bob
            bcy = 42 + bob
            self.draw_body(d, cx, bcy, 13, 9)
            self.draw_legs_standing(d, cx, bcy + 9)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12)
            self.draw_face(d, cx, hcy, mouth_open=mouth_open)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 13, bcy)

        return self.make_frame(draw)

    def _frame_happy(self, frame):
        bounce = [0, -3, -5, -3, 0, -2][frame % 6]

        def draw(d):
            cx, hcy = 32, 24 + bounce
            bcy = 42 + bounce
            self.draw_body(d, cx, bcy, 13, 9)
            self.draw_legs_standing(d, cx, bcy + 9)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12, variant="happy")
            self.draw_face(d, cx, hcy, eye_open=False, mouth_open=True)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 13, bcy, offset=frame % 3 - 1)
            self.draw_sparkles(d, cx, hcy, frame)

        return self.make_frame(draw)

    def _frame_sad(self, frame):
        droop = [0, 1, 2, 1][frame % 4]

        def draw(d):
            cx, hcy = 32, 25 + droop
            bcy = 43 + droop
            self.draw_body(d, cx, bcy, 13, 9)
            self.draw_legs_standing(d, cx, bcy + 9)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12, variant="sad")
            self.draw_face(d, cx, hcy, eye_dy=2)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 13, bcy + 2)  # Tail droops

        return self.make_frame(draw)

    def _frame_sleep(self, frame):
        bob = [0, 1, 0, 1][frame % 4]

        def draw(d):
            cx, hcy = 32, 26 + bob
            bcy = 44 + bob
            self.draw_body(d, cx, bcy, 14, 8)
            self.draw_legs_sitting(d, cx, bcy + 8)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12, variant="sleep")
            self.draw_face(d, cx, hcy, eye_open=False)
            self.draw_accessory(d, cx, hcy)
            self.draw_zzz(d, cx, hcy, frame)

        return self.make_frame(draw)

    def _frame_stretch(self, frame):
        # 0=start, 1=stretching forward, 2=full stretch, 3=returning
        stretch_x = [0, 3, 5, 2][frame % 4]
        stretch_y = [0, 2, 3, 1][frame % 4]

        def draw(d):
            cx = 32 - stretch_x // 2
            hcy = 24 + stretch_y
            bcy = 42 + stretch_y // 2
            # Body stretches forward
            brx = 13 + stretch_x
            self.draw_body(d, cx + stretch_x, bcy, brx, 9)
            self.draw_legs_standing(d, cx + stretch_x, bcy + 9)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12)
            self.draw_face(d, cx, hcy, mouth_open=frame == 2)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + brx + stretch_x, bcy)

        return self.make_frame(draw)

    def _frame_wag(self, frame):
        wag_offset = [0, 3, 0, -3][frame % 4]

        def draw(d):
            cx, hcy = 32, 24
            bcy = 42
            self.draw_body(d, cx, bcy, 13, 9)
            self.draw_legs_standing(d, cx, bcy + 9)
            self.draw_head(d, cx, hcy, 15, 12)
            self.draw_ears(d, cx, hcy, 15, 12, variant="happy")
            self.draw_face(d, cx, hcy, mouth_open=True)
            self.draw_accessory(d, cx, hcy)
            self.draw_tail(d, cx + 13, bcy, offset=wag_offset)

        return self.make_frame(draw)

    # -- Sprite Sheet --

    def generate_sheet(self) -> Image.Image:
        """Generate the complete sprite sheet."""
        sheet = Image.new("RGBA", (SHEET_W, SHEET_H), (0, 0, 0, 0))

        for anim_name, config in ANIMATIONS.items():
            row = config["row"]
            frames = self.generate_frames(anim_name)
            for col, frame in enumerate(frames):
                x = col * FRAME_SIZE
                y = row * FRAME_SIZE
                sheet.paste(frame, (x, y), frame)

        return sheet


# ============================================================================
# White Maltese (线条小狗 - 白色马尔济斯)
# ============================================================================

MALTESE_PALETTE = {
    "body":     "#FAFAFA",
    "outline":  "#4A4A5A",
    "ear_inner":"#FFD1DC",
    "eye":      "#2A2A3A",
    "nose":     "#FF9CAD",
    "mouth":    "#E8899E",
    "tongue":   "#FF7B9C",
    "paw":      "#FFD1DC",
    "bow":      "#FF4455",
    "bow_dark": "#CC2233",
    "sparkle":  "#FFD700",
    "zzz":      "#9999CC",
}


class MalteseDog(DogSprite):
    """White Maltese - tsundere 傲娇撒娇精"""

    def __init__(self):
        super().__init__(MALTESE_PALETTE)

    def draw_ears(self, draw, cx, head_cy, head_rx, head_ry, variant="normal"):
        p = self.p
        ear_base_y = head_cy - head_ry + 2

        if variant == "sad":
            # Droopy ears
            # Left ear
            ellipse_fill(draw, cx - 12, ear_base_y + 4, 5, 7, p["outline"])
            ellipse_fill(draw, cx - 12, ear_base_y + 4, 4, 6, p["body"])
            ellipse_fill(draw, cx - 12, ear_base_y + 5, 2, 4, p["ear_inner"])
            # Right ear
            ellipse_fill(draw, cx + 12, ear_base_y + 4, 5, 7, p["outline"])
            ellipse_fill(draw, cx + 12, ear_base_y + 4, 4, 6, p["body"])
            ellipse_fill(draw, cx + 12, ear_base_y + 5, 2, 4, p["ear_inner"])
        elif variant == "happy":
            # Perky ears, slightly raised
            # Left ear (pointed up)
            ellipse_fill(draw, cx - 11, ear_base_y - 4, 5, 7, p["outline"])
            ellipse_fill(draw, cx - 11, ear_base_y - 4, 4, 6, p["body"])
            ellipse_fill(draw, cx - 11, ear_base_y - 3, 2, 4, p["ear_inner"])
            # Right ear
            ellipse_fill(draw, cx + 11, ear_base_y - 4, 5, 7, p["outline"])
            ellipse_fill(draw, cx + 11, ear_base_y - 4, 4, 6, p["body"])
            ellipse_fill(draw, cx + 11, ear_base_y - 3, 2, 4, p["ear_inner"])
        elif variant == "sleep":
            # Flat ears
            ellipse_fill(draw, cx - 13, ear_base_y + 2, 6, 4, p["outline"])
            ellipse_fill(draw, cx - 13, ear_base_y + 2, 5, 3, p["body"])
            ellipse_fill(draw, cx + 13, ear_base_y + 2, 6, 4, p["outline"])
            ellipse_fill(draw, cx + 13, ear_base_y + 2, 5, 3, p["body"])
        else:
            # Normal pointed ears
            # Left ear
            ellipse_fill(draw, cx - 11, ear_base_y - 2, 5, 7, p["outline"])
            ellipse_fill(draw, cx - 11, ear_base_y - 2, 4, 6, p["body"])
            ellipse_fill(draw, cx - 11, ear_base_y - 1, 2, 4, p["ear_inner"])
            # Right ear
            ellipse_fill(draw, cx + 11, ear_base_y - 2, 5, 7, p["outline"])
            ellipse_fill(draw, cx + 11, ear_base_y - 2, 4, 6, p["body"])
            ellipse_fill(draw, cx + 11, ear_base_y - 1, 2, 4, p["ear_inner"])

    def draw_accessory(self, draw, cx, head_cy):
        """Red bow on the right ear."""
        p = self.p
        bow_x = cx + 14
        bow_y = head_cy - 10
        # Bow center
        rect(draw, bow_x - 1, bow_y - 1, 3, 3, p["bow_dark"])
        # Bow left wing
        rect(draw, bow_x - 5, bow_y - 2, 4, 5, p["bow"])
        rect(draw, bow_x - 4, bow_y - 1, 3, 3, p["bow_dark"])
        # Bow right wing
        rect(draw, bow_x + 2, bow_y - 2, 4, 5, p["bow"])
        rect(draw, bow_x + 2, bow_y - 1, 3, 3, p["bow_dark"])

    def draw_tail(self, draw, body_cx, body_cy, offset=0):
        """Small fluffy tail curving up."""
        p = self.p
        tx = body_cx + 2 + offset
        ty = body_cy - 4
        # Small curved tail (3px fluffy ball)
        ellipse_fill(draw, tx, ty, 4, 3, p["outline"])
        ellipse_fill(draw, tx, ty, 3, 2, p["body"])


# ============================================================================
# Golden Retriever (线条小狗 - 金色小金毛)
# ============================================================================

GOLDEN_PALETTE = {
    "body":     "#F5D5A0",
    "outline":  "#8B6B3D",
    "ear_dark": "#D4A060",
    "eye":      "#2A2A3A",
    "nose":     "#5C3D2E",
    "mouth":    "#8B6B4A",
    "tongue":   "#FF8B9E",
    "paw":      "#E8C090",
    "collar":   "#4A90D9",
    "collar_dark": "#3570B0",
    "sparkle":  "#FFE44D",
    "zzz":      "#9999CC",
}


class GoldenDog(DogSprite):
    """Golden Retriever - calm_supportive 情绪稳定神队友"""

    def __init__(self):
        super().__init__(GOLDEN_PALETTE)

    def draw_ears(self, draw, cx, head_cy, head_rx, head_ry, variant="normal"):
        p = self.p
        ear_base_y = head_cy - head_ry + 4

        if variant == "sad":
            # Extra droopy floppy ears
            ellipse_fill(draw, cx - 14, ear_base_y + 6, 6, 9, p["outline"])
            ellipse_fill(draw, cx - 14, ear_base_y + 6, 5, 8, p["ear_dark"])
            ellipse_fill(draw, cx + 14, ear_base_y + 6, 6, 9, p["outline"])
            ellipse_fill(draw, cx + 14, ear_base_y + 6, 5, 8, p["ear_dark"])
        elif variant == "happy":
            # Slightly perky floppy ears
            ellipse_fill(draw, cx - 14, ear_base_y + 1, 6, 8, p["outline"])
            ellipse_fill(draw, cx - 14, ear_base_y + 1, 5, 7, p["ear_dark"])
            ellipse_fill(draw, cx + 14, ear_base_y + 1, 6, 8, p["outline"])
            ellipse_fill(draw, cx + 14, ear_base_y + 1, 5, 7, p["ear_dark"])
        elif variant == "sleep":
            # Flat floppy ears
            ellipse_fill(draw, cx - 14, ear_base_y + 4, 7, 5, p["outline"])
            ellipse_fill(draw, cx - 14, ear_base_y + 4, 6, 4, p["ear_dark"])
            ellipse_fill(draw, cx + 14, ear_base_y + 4, 7, 5, p["outline"])
            ellipse_fill(draw, cx + 14, ear_base_y + 4, 6, 4, p["ear_dark"])
        else:
            # Normal floppy ears (hang down)
            ellipse_fill(draw, cx - 14, ear_base_y + 3, 6, 9, p["outline"])
            ellipse_fill(draw, cx - 14, ear_base_y + 3, 5, 8, p["ear_dark"])
            ellipse_fill(draw, cx + 14, ear_base_y + 3, 6, 9, p["outline"])
            ellipse_fill(draw, cx + 14, ear_base_y + 3, 5, 8, p["ear_dark"])

    def draw_accessory(self, draw, cx, head_cy):
        """Blue collar around neck."""
        p = self.p
        collar_y = head_cy + 11
        # Collar band
        rect(draw, cx - 11, collar_y, 23, 4, p["collar"])
        rect(draw, cx - 10, collar_y + 1, 21, 2, p["collar_dark"])
        # Small tag
        rect(draw, cx - 2, collar_y + 4, 4, 3, "#FFD700")
        rect(draw, cx - 1, collar_y + 5, 2, 1, "#CC9900")

    def draw_tail(self, draw, body_cx, body_cy, offset=0):
        """Fluffy golden tail."""
        p = self.p
        tx = body_cx + 3 + offset
        ty = body_cy - 3
        # Fluffy tail (larger, curvier)
        ellipse_fill(draw, tx + 2, ty - 2, 5, 4, p["outline"])
        ellipse_fill(draw, tx + 2, ty - 2, 4, 3, p["body"])
        # Tail tip highlight
        ellipse_fill(draw, tx + 4, ty - 3, 2, 2, p["ear_dark"])

    def draw_head(self, draw, cx, cy, rx, ry):
        """Slightly larger head for the golden."""
        super().draw_head(draw, cx, cy, rx + 1, ry)

    def draw_body(self, draw, cx, cy, rx, ry):
        """Slightly larger body."""
        super().draw_body(draw, cx, cy, rx + 1, ry + 1)

    def get_nose_color(self):
        return self.p["nose"]

    def get_mouth_color(self):
        return self.p["mouth"]

    # Golden has a permanently friendly expression - override face slightly
    def draw_face(self, draw, cx, cy, eye_open=True, mouth_open=False,
                  eye_dy=0, mouth_dy=0):
        p = self.p
        # Eyes - slightly rounder/warmer
        if eye_open:
            rect(draw, cx - 7, cy + eye_dy - 1, 4, 4, p["eye"])
            rect(draw, cx + 3, cy + eye_dy - 1, 4, 4, p["eye"])
            # Highlights
            px(draw, cx - 6, cy + eye_dy - 1, "#FFFFFF")
            px(draw, cx + 4, cy + eye_dy - 1, "#FFFFFF")
            px(draw, cx - 5, cy + eye_dy, "#FFFFFF")
            px(draw, cx + 5, cy + eye_dy, "#FFFFFF")
        else:
            # Happy closed eyes - curved lines
            rect(draw, cx - 8, cy + eye_dy, 6, 1, p["eye"])
            rect(draw, cx + 2, cy + eye_dy, 6, 1, p["eye"])
            # Slight curve
            px(draw, cx - 7, cy + eye_dy - 1, p["eye"])
            px(draw, cx - 3, cy + eye_dy - 1, p["eye"])
            px(draw, cx + 3, cy + eye_dy - 1, p["eye"])
            px(draw, cx + 7, cy + eye_dy - 1, p["eye"])

        # Nose (slightly bigger)
        rect(draw, cx - 2, cy + 4 + mouth_dy, 4, 3, self.get_nose_color())

        # Mouth
        if mouth_open:
            rect(draw, cx - 3, cy + 8 + mouth_dy, 6, 3, self.get_mouth_color())
            rect(draw, cx - 1, cy + 9 + mouth_dy, 4, 2, p["tongue"])
        else:
            # Smile - wider than maltese
            rect(draw, cx - 3, cy + 8 + mouth_dy, 7, 1, self.get_mouth_color())
            px(draw, cx - 3, cy + 7 + mouth_dy, self.get_mouth_color())
            px(draw, cx + 3, cy + 7 + mouth_dy, self.get_mouth_color())


# ============================================================================
# Main
# ============================================================================

def main():
    """Generate sprite sheets for all dog characters."""
    # Determine output directory
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    sprites_dir = project_root / "public" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)

    characters = {
        "maltese": MalteseDog(),
        "golden": GoldenDog(),
    }

    for name, dog in characters.items():
        print(f"Generating {name} sprite sheet...")
        sheet = dog.generate_sheet()
        output_path = sprites_dir / f"{name}.png"
        sheet.save(str(output_path), "PNG")
        print(f"  Saved: {output_path} ({sheet.width}x{sheet.height})")

        # Also generate a 2x upscaled preview
        preview = sheet.resize(
            (sheet.width * DISPLAY_SCALE, sheet.height * DISPLAY_SCALE),
            Image.NEAREST,  # Keep pixel-perfect edges
        )
        preview_path = sprites_dir / f"{name}_preview.png"
        preview.save(str(preview_path), "PNG")
        print(f"  Preview: {preview_path} ({preview.width}x{preview.height})")

    print("\nDone! Sprite sheets generated successfully.")
    print(f"Output directory: {sprites_dir}")

    # Print animation info
    print("\nSprite Sheet Layout:")
    print(f"  Frame size: {FRAME_SIZE}x{FRAME_SIZE}")
    print(f"  Sheet size: {SHEET_W}x{SHEET_H}")
    print(f"  Rows: {NUM_ROWS} (one per animation)")
    print(f"  Max columns: {MAX_FRAMES}")
    print("\nAnimations:")
    for name, config in ANIMATIONS.items():
        print(f"  Row {config['row']}: {name} ({config['frames']} frames)")


if __name__ == "__main__":
    main()

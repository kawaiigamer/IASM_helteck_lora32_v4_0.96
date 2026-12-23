from typing import Dict

import framebuf
from ssd1306 import SSD1306_I2C
from micropython import const

from .byte_fonts import ByteFontTables, Seqs

def auto_render(func):
    def wrapper(self, *args, **kwargs):
        self.clear()
        result = func(self, *args, **kwargs)
        self.show()
        return result
    return wrapper


class DisplayDrawMode:
    MODE_CLEAR = const(0) # Clear before draw only
    MODE_APPEND = const(1) # Do not cals any oled methods
    MODE_FINAL = const(2) # Shown frame at oled only
    MODE_SOLE = const(3) # Clear before draw & Shown frame at oled


class SSD1306_I2C_Extended(SSD1306_I2C):

    def _size_params(self, size: int) -> Dict[str, int]:
        return {"lines": self.height // (size + 1), "line_len": self.width // (size + 1)}

    @property
    def supported_fonts_sizes(self) -> Dict[int, Dict[str, int]]:
        return {6: self._size_params(6), 7: self._size_params(7), 8: self._size_params(7)}

    @property
    def supported_chars(self) -> str:
        return Seqs.STD

    def clear(self) -> None:
        self.fill(0)

    def text_utf8(self, text: str, size: int = 6, x_pos: int = 0, y_pos: int = 0, wrap: bool = True, mode: int = DisplayDrawMode.MODE_SOLE) -> None:
        if mode == DisplayDrawMode.MODE_SOLE or mode == DisplayDrawMode.MODE_CLEAR:
            self.clear()
        if  size == 7:
            byte_table = ByteFontTables.STD_7x7
        elif size== 6:
            byte_table = ByteFontTables.STD_6x6
        else:
            self.text(text, x_pos, y_pos)
            return
        advance = size + 1
        glyph_buf = bytearray(size)
        x = x_pos
        y = y_pos
        for char in text:
            if char == "\n":
                x = x_pos
                y += advance
                continue
            if wrap and x + size > self.width:
                x = x_pos
                y += advance
            idx = Seqs.STD.find(char)
            if idx >= 0:
                offset = idx * size
                glyph_buf[:] = byte_table[offset: offset + size]
                fb = framebuf.FrameBuffer(glyph_buf, size, size, framebuf.MONO_HLSB, 8)
                self.blit(fb, x, y)
            x += advance
        if mode == DisplayDrawMode.MODE_SOLE or mode == DisplayDrawMode.MODE_FINAL:
            self.show()

    def progress_bar(self, percent: float, width: int = 104, height: int = 12, x: int = 12, y: int = 45, mode: int = DisplayDrawMode.MODE_SOLE) -> None:
        if not 0.0 <= percent <= 100.0:
            raise ValueError("PERCENT MUST BE BETWEEN 0 AND 100")
        if width < 4 or height < 4:
            raise ValueError("INVALID PROGRESS BAR SIZE")
        if x < 0 or y < 0 or x + width > self.width or y + height > self.height:
            raise ValueError("PROGRESS BAR OUT OF DISPLAY BOUNDS")
        if mode == DisplayDrawMode.MODE_SOLE or mode == DisplayDrawMode.MODE_CLEAR:
            self.clear()
        self.rect(x, y, width, height, 1)
        fill_w = int((width - 4) * (percent / 100.0))
        self.fill_rect(x + 2, y + 2, fill_w, height - 4, 1)
        if mode == DisplayDrawMode.MODE_SOLE or mode == DisplayDrawMode.MODE_FINAL:
            self.show()

    @auto_render
    def center_text_utf8(self, text: str, y: int, size: int = 8) -> None:
        x = (self.width - len(text) * 8) // 2
        self.text_utf8(text, size, max(0, x), y)

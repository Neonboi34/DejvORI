"""Edycja BMP bez zmiany naglowka: widok numpy na piksele (gora-dol)."""
import numpy as np

class Bmp:
    def __init__(self, path):
        self.path = path
        self.data = bytearray(open(path, 'rb').read())
        d = self.data
        self.off = int.from_bytes(d[10:14], 'little')
        self.w = int.from_bytes(d[18:22], 'little', signed=True)
        self.h = int.from_bytes(d[22:26], 'little', signed=True)
        self.bpp = int.from_bytes(d[28:30], 'little')
        self.stride = ((self.w * self.bpp // 8) + 3) // 4 * 4
        buf = np.frombuffer(self.data, np.uint8, count=self.stride * abs(self.h), offset=self.off)
        rows = buf.reshape(abs(self.h), self.stride)
        if self.h > 0: rows = rows[::-1]
        self.rows = rows
    def pixels(self):
        """Kopia pikseli: (h, w) albo (h, w, 3) w RGB."""
        if self.bpp == 8: return self.rows[:, :self.w].copy()
        a = self.rows[:, :self.w * 3].reshape(abs(self.h), self.w, 3)
        return a[..., ::-1].copy()
    def put(self, arr):
        rows = np.array(self.rows)
        if self.bpp == 8: rows[:, :self.w] = arr
        else: rows[:, :self.w * 3] = arr[..., ::-1].reshape(abs(self.h), self.w * 3)
        if self.h > 0: rows = rows[::-1]
        self.data[self.off:self.off + rows.size] = rows.tobytes()
    def save(self, path=None):
        with open(path or self.path, 'r+b' if path is None else 'wb') as f:
            f.write(self.data); f.truncate()

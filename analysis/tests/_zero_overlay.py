"""Run forefst on an image as if some 4 KiB blocks were zero, without writing a damaged copy: the image's file object
is wrapped in process so the bytes of the given blocks read as 0x00 (stdlib only; used by test_1142_f7_mlog_interior).

    python3 _zero_overlay.py TOOL IMAGE BASE:START-END[,START-END] -- ARGS...     (hex; block b at BASE + b * 0x1000)
"""
import builtins, io, os, runpy, sys

tool, image, spec = sys.argv[1], sys.argv[2], sys.argv[3]
args = sys.argv[sys.argv.index("--") + 1:]
base_s, ranges_s = spec.split(":", 1)
BASE = int(base_s, 16)
RANGES = [(BASE + int(a, 16) * 0x1000, BASE + (int(b, 16) + 1) * 0x1000)
          for a, b in (r.split("-") for r in ranges_s.split(","))]
REAL = os.path.realpath(image)
_open = builtins.open


class Zeroed(io.RawIOBase):
    def __init__(self, fh):
        self.fh = fh

    def readable(self): return True
    def seekable(self): return True
    def seek(self, off, whence=0): return self.fh.seek(off, whence)
    def tell(self): return self.fh.tell()
    def fileno(self): return self.fh.fileno()

    def close(self):
        self.fh.close()
        super().close()

    def read(self, n=-1):
        pos = self.fh.tell()
        data = self.fh.read(n)
        end, buf = pos + len(data), None
        for a, b in RANGES:
            lo, hi = max(a, pos), min(b, end)
            if lo < hi:
                buf = bytearray(data) if buf is None else buf
                buf[lo - pos:hi - pos] = b"\x00" * (hi - lo)
        return bytes(buf) if buf is not None else data

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


def patched(file, mode="r", *a, **k):
    fh = _open(file, mode, *a, **k)
    # only a path names the image (a file descriptor never does)
    if ("b" in mode and "r" in mode and "+" not in mode and isinstance(file, (str, bytes, os.PathLike))
            and os.path.realpath(file) == REAL):
        return Zeroed(fh)
    return fh


builtins.open = patched
sys.argv = [tool, image] + args
runpy.run_path(tool, run_name="__main__")

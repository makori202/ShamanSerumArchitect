"""Serum 2 .SerumPreset container: 'XferJson\\0' + u64 json-length + metadata JSON + u32 body-length + u32 2 + zstd(CBOR).

Layout confirmed on 312 real presets (Serum 2.0.16 and 2.0.22) and matches the public notes of
KennethWussmann/serum-preset-packager. The 'hash' field in the metadata is not verified by
that tool either; we write md5(body) (an assumption, not a documented rule)."""
import hashlib, json, struct
from . import cbor

MAGIC = b"XferJson\x00"

def _zstd():
    try:
        import zstandard
        c, d = zstandard.ZstdCompressor(level=3), zstandard.ZstdDecompressor()
        return (lambda b: c.compress(b)), (lambda b, n: d.decompress(b, max_output_size=n))
    except ImportError:
        import ctypes, ctypes.util
        name = ctypes.util.find_library("zstd") or "libzstd.so.1"
        lib = ctypes.CDLL(name)
        lib.ZSTD_decompress.restype = ctypes.c_size_t
        lib.ZSTD_compress.restype = ctypes.c_size_t
        lib.ZSTD_compressBound.restype = ctypes.c_size_t
        lib.ZSTD_isError.restype = ctypes.c_uint
        def comp(b):
            cap = lib.ZSTD_compressBound(ctypes.c_size_t(len(b)))
            out = ctypes.create_string_buffer(cap)
            r = lib.ZSTD_compress(out, ctypes.c_size_t(cap), b, ctypes.c_size_t(len(b)), 3)
            if lib.ZSTD_isError(r): raise ValueError("zstd compress failed")
            return out.raw[:r]
        def dec(b, n):
            out = ctypes.create_string_buffer(n)
            r = lib.ZSTD_decompress(out, ctypes.c_size_t(n), b, ctypes.c_size_t(len(b)))
            if lib.ZSTD_isError(r): raise ValueError("zstd decompress failed")
            return out.raw[:r]
        return comp, dec

_comp, _dec = _zstd()

def loads(data: bytes):
    if data[:9] != MAGIC: raise ValueError("not a SerumPreset (bad magic)")
    n = struct.unpack("<Q", data[9:17])[0]
    meta = json.loads(data[17:17 + n].decode("utf8"))
    rest = data[17 + n:]
    size, flag = struct.unpack("<II", rest[:8])
    body = _dec(rest[8:], size)
    return meta, cbor.loads(body), flag

def dumps(meta: dict, tree: dict, flag: int = 2) -> bytes:
    body = cbor.dumps(tree)
    meta = dict(meta); meta["hash"] = hashlib.md5(body).hexdigest()
    mb = json.dumps(meta, separators=(",", ":"), ensure_ascii=False).encode("utf8")
    return MAGIC + struct.pack("<Q", len(mb)) + mb + struct.pack("<II", len(body), flag) + _comp(body)

def read(path):
    with open(path, "rb") as f: return loads(f.read())

def write(path, meta, tree):
    with open(path, "wb") as f: f.write(dumps(meta, tree))

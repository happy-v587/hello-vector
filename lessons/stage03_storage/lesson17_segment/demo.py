import io
import json
import struct
import zlib

file = io.BytesIO()
file.write(b"V1")
offsets = {}
for i in [101, 205]:
    data = json.dumps({"id": i, "vector": [1, 0]}).encode()
    offsets[i] = file.tell()
    file.write(struct.pack("<II", len(data), zlib.crc32(data)) + data)
file.seek(offsets[205])
size, crc = struct.unpack("<II", file.read(8))
raw = file.read(size)
assert len(raw) == size and zlib.crc32(raw) == crc
print(offsets, json.loads(raw))
print("修改后校验通过", zlib.crc32(raw[:-1] + b"!") == crc)

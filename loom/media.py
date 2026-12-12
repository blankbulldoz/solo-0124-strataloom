import hashlib
import os
import tempfile

from .geometry import SHAPE
from .samples import layers


class Media:
    def __init__(self):
        self.files = {
            name: tempfile.TemporaryFile(prefix="strataloom-")
            for name in ("first", "second")
        }
        hashes = {name: hashlib.sha256() for name in self.files}
        try:
            for pair in layers():
                for (name, file), data in zip(self.files.items(), pair):
                    file.write(data)
                    hashes[name].update(data)
            for file in self.files.values():
                file.flush()
        except BaseException:
            self.close()
            raise
        self.catalog = {
            n: dict(sha256=hashes[n].hexdigest(), bytes=f.tell(), shape=SHAPE)
            for n, f in self.files.items()
        }

    def descriptor(self, volume):
        return self.files[volume].fileno()

    def close(self):
        for f in self.files.values():
            f.close()


class Positioned:
    def __init__(self, descriptor):
        self.fd = descriptor
        self.calls = 0
        self.fetched = 0

    def take(self, offset, length):
        parts = []
        while length:
            piece = os.pread(self.fd, length, offset)
            self.calls += 1
            if not piece:
                raise OSError("采样体提前结束")
            self.fetched += len(piece)
            length -= len(piece)
            offset += len(piece)
            parts.append(piece)
        return b"".join(parts)

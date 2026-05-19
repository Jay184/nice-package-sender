import struct

from .payload import create_payload, create_payload_from_file, send_payload
from .manifest_store import ManifestStore
from .models import PKGManifest, PkgPiece

from nice_package_sender.ps4 import SFOContentType


def build_pkg_message(url: str, name: str, content_id: str, pkg_type: SFOContentType, size: int, icon_bytes: bytes | None = None) -> bytes:
    buf = bytearray()

    def u32(v): buf.extend(struct.pack("<I", v))
    def u64(v): buf.extend(struct.pack("<Q", v))

    def write_bytes(b: bytes):
        u32(len(b))
        buf.extend(b)

    u32(1)  # message type

    write_bytes(url.encode())
    write_bytes(name.encode())
    write_bytes(content_id.encode())
    write_bytes(f"PS4{pkg_type.value.upper()}".encode())

    u64(size)

    write_bytes(icon_bytes or b"")

    return bytes(buf)

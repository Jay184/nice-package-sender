from pathlib import Path
import asyncio
import socket
import struct

import aiofiles


def patch(data: bytearray, marker: bytes, capacity: int, value: bytes):
    pos = data.find(marker)

    if pos == -1:
        raise ValueError(f"Marker {marker!r} not found")

    if len(value) > capacity:
        raise ValueError(
            f"Value too large for buffer ({len(value)} > {capacity - 1})"
        )

    data[pos:pos + capacity] = b"\x00" * capacity
    data[pos:pos + len(value)] = value


def create_payload(template: bytearray, ip: str, port: int) -> None:
    ip_bytes = socket.inet_aton(ip)
    value = ip_bytes + struct.pack(">H", port)

    marker = b"\xb4\xb4\xb4\xb4\xb4\xb4"
    patch(template, marker, len(marker), value)


async def create_payload_from_file(file_path: str | Path, ip: str, port: int) -> bytes:
    async with aiofiles.open(file_path, mode="rb") as f:
        byte_data = bytearray(await f.read())
        create_payload(byte_data, ip, port)
        return byte_data


async def send_payload(
    host: str,
    data: bytes,
    *,
    port: int = 9090,
) -> None:
    """Send a raw payload to the target host.

    Args:
        host: Target host
        data: Raw payload bytes.
        port: Target port (e.g. 9020 or 9090).
    """
    reader, writer = await asyncio.open_connection(host, port)

    try:
        writer.write(data)
        await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()

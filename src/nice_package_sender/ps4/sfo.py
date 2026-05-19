from typing import Any
from enum import Enum
import struct


class ContentType(Enum):
    AC = "ac"   # Additional Content (PS4 themes etc.)
    BD = "bd"   # Blu-ray Disc
    GC = "gc"   # Game Content (uncertain meaning)
    GD = "gd"   # Game Digital Application (SCE_LNC_APP_TYPE_BIG_APP)
    GDA = "gda" # System Application (SCE_LNC_APP_TYPE_MINI_APP)
    GDB = "gdb" # Invalid (SCE_LNC_APP_TYPE_INVALID)
    GDC = "gdc" # Non-Game Big Application (SCE_LNC_APP_TYPE_BIG_APP)
    GDD = "gdd" # Background Application (SCE_LNC_APP_TYPE_DAEMON)
    GDE = "gde" # Non-Game Mini App / Video Service Native App
    GDG = "gdg" # CommonDialog (SCE_LNC_APP_TYPE_CDLG)
    GDK = "gdk" # Video Service Web App
    GDL = "gdl" # PS Cloud Beta App (SCE_LNC_APP_TYPE_SHELL_APP)
    GDO = "gdO" # PS2 Classic (note: ambiguous casing in source)
    GP = "gp"   # Game Application Patch
    GPC = "gpc" # Non-Game Big App Patch
    GPD = "gpd" # Background Application Patch
    GPE = "gpe" # Non-Game Mini App Patch / Video Service Native App Patch
    GPK = "gpk" # Video Service Web App Patch
    GPL = "gpl" # PS Cloud Beta App Patch
    SD = "sd"   # Save Data
    LA = "la"   # License Area (Vita?)
    WDA = "wda" # Unknown (e.g. Vita User's Guide)


class SFO:
    _HEADER = struct.Struct("<5I")
    _ENTRY = struct.Struct("<HHIII")

    def __init__(self, data: bytes):
        self._data = data
        self._values = {}
        self._parse()

    def _parse(self):
        data = self._data

        sfo_offset = data.find(b"\x00PSF")
        if sfo_offset == -1:
            raise ValueError("PSF header not found")

        magic, version, key_off, data_off, count = self._HEADER.unpack_from(data, sfo_offset)

        if magic != 0x46535000:
            raise ValueError("Invalid SFO magic")

        index_start = sfo_offset + 0x14

        for i in range(count):
            key_offset, fmt, param_len, param_max_len, data_offset = \
                self._ENTRY.unpack_from(data, index_start + i * 0x10)

            key_addr = sfo_offset + key_off + key_offset
            key = self._read_cstring(data, key_addr)

            value_addr = sfo_offset + data_off + data_offset
            raw = data[value_addr:value_addr + param_len]

            self._values[key] = self._decode_value(fmt, raw)

    def get(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self._values[key]

    def __contains__(self, key: str) -> bool:
        return key in self._values

    def keys(self):
        return self._values.keys()

    def items(self):
        return self._values.items()

    def values(self):
        return self._values.values()

    @staticmethod
    def _read_cstring(buf: bytes, start: int) -> str:
        end = buf.find(b"\x00", start)
        return buf[start:end].decode("utf-8")

    @staticmethod
    def _decode_value(fmt: int, raw: bytes) -> str | int | Any:
        if fmt == 0x0204:  # UTF-8
            return raw.rstrip(b"\x00").decode("utf-8")
        elif fmt == 0x0404:  # integer
            return int.from_bytes(raw, "little")
        return raw  # fallback
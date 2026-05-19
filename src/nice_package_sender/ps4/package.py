from typing import BinaryIO, Self
from dataclasses import dataclass
from pathlib import Path
from enum import Enum
import struct
import contextlib
import os


class PackageType(Enum):
    PAID_STANDALONE_FULL = 1
    UPGRADABLE = 2
    DEMO = 3
    FREEMIUM = 4


class DRMType(Enum):
    NONE = 0x0
    PS4 = 0xF


class ContentType(Enum):
    CONTENT_TYPE_GD = 0x1A
    CONTENT_TYPE_AC = 0x1B
    CONTENT_TYPE_AL = 0x1C
    CONTENT_TYPE_DP = 0x1E


class IROTag(Enum):
    SHAREFACTORY_THEME = 0x1
    SYSTEM_THEME = 0x2


@dataclass
class FileEntry:
    file_id: int
    offset: int
    size: int
    fn_offset: int
    flags1: int
    flags2: int
    padding: int
    name: str | None = None

    @property
    def encrypted(self) -> bool:
        return (self.flags1 & 0x80000000) != 0

    @property
    def key_index(self) -> int:
        return (self.flags2 & 0xF00) >> 12


class Package:
    HEADER_FORMAT = ">5I2H2I4Q36s12s12I"
    ENTRY_FORMAT = ">6IQ"

    MAGIC = 0x7F434E54
    TYPE_MASK = 0x0000FFFF
    TYPE_THEME = 0x81000001
    TYPE_GAME = 0x40000001
    FLAG_RETAIL = 1 << 31
    FLAG_ENCRYPTED = 0x80000000

    def __init__(self, fp: BinaryIO):
        self._fp = fp
        self._files: dict[int, FileEntry] = {}

    @classmethod
    def open(cls, path: str | Path) -> Self:
        if not os.path.isfile(path):
            raise FileNotFoundError(path)


        fp = open(path, "rb")
        pkg = cls(fp)
        pkg._parse()
        return pkg

    def close(self):
        if self._fp:
            self._fp.close()

    def _parse(self):
        fp = self._fp

        header_size = struct.calcsize(self.HEADER_FORMAT)
        data = fp.read(header_size)

        unpacked = struct.unpack(self.HEADER_FORMAT, data)

        (
            self.pkg_magic,
            self.pkg_type,
            _,
            self.pkg_file_count,
            self.pkg_entry_count,
            _,
            _,
            self.pkg_table_offset,
            self.pkg_entry_data_size,
            self.pkg_body_offset,
            self.pkg_body_size,
            self.pkg_content_offset,
            self.pkg_content_size,
            content_id,
            _,
            drm_type,
            content_type,
            self.pkg_content_flags,
            self.pkg_promote_size,
            self.pkg_version_date,
            self.pkg_version_hash,
            *_rest
        ) = unpacked

        with contextlib.suppress(Exception):  # TODO there's issues with some package formats
            self.pkg_content_id = content_id.decode().strip("\x00")
            self.pkg_drm_type = DRMType(drm_type)
            self.pkg_content_type = ContentType(content_type)

            self._load_file_entries()
            self._load_filenames()

    def _load_file_entries(self):
        fp = self._fp
        fp.seek(self.pkg_table_offset)

        entry_size = struct.calcsize(self.ENTRY_FORMAT)

        for _ in range(self.pkg_entry_count):
            data = fp.read(entry_size)
            file_id, fn_offset, flags1, flags2, offset, size, padding = struct.unpack(
                self.ENTRY_FORMAT, data
            )

            self._files[file_id] = FileEntry(
                file_id=file_id,
                offset=offset,
                size=size,
                fn_offset=fn_offset,
                flags1=flags1,
                flags2=flags2,
                padding=padding,
            )

    def _load_filenames(self):
        fp = self._fp

        name_table = self._files.get(0x200)
        if not name_table:
            return

        base_offset = name_table.offset

        for entry in self._files.values():
            fp.seek(base_offset + entry.fn_offset)

            chars = []
            while True:
                c = fp.read(1)
                if c == b"\x00":
                    break
                chars.append(c.decode("ascii"))

            entry.name = "".join(chars) if chars else None

    def is_package(self) -> bool:
        self._fp.seek(0)
        magic = self._fp.read(4)
        # Package file header magic (https://www.psdevwiki.com/ps4/PKG_files)
        return magic == b'\x7f\x43\x4e\x54'

    def get_content_id(self) -> str:
        self._fp.seek(0x40)
        return self._fp.read(0x24).decode()

    def get_entry(self, identifier: int | str) -> FileEntry:
        if isinstance(identifier, int):
            if identifier in self._files:
                return self._files[identifier]
        else:
            for entry in self._files.values():
                if entry.name == identifier:
                    return entry

        raise KeyError(f"File not found: {identifier}")

    def read_file(self, identifier: int | str) -> bytes:
        entry = self.get_entry(identifier)
        self._fp.seek(entry.offset)
        return self._fp.read(entry.size)

    def iter_files(self):
        return self._files.values()

    def extract_to_path(self, identifier: int | str, path: str | Path):
        data = self.read_file(identifier)

        path = Path(path)
        if path.parent != Path():
            path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("wb") as f:
            f.write(data)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

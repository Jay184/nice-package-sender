from typing import Generator
from pathlib import Path
import os
import base64
import contextlib

from .package import Package
from .package_info import PackageInfo
from .sfo import SFO, ContentType


def format_system_version(value: int | None, *, include_patch: bool = False) -> str:
    major = (value >> 24) & 0xFF
    minor = (value >> 16) & 0xFF
    patch = (value >> 8) & 0xFF

    if include_patch and patch:
        return f"{major}.{minor:02d}.{patch:02d}"
    return f"{major}.{minor:02d}"


def load_package_info(file_path: str | Path, item: Package) -> PackageInfo:
    sfo = SFO(item.read_file("param.sfo"))

    try:
        icon_bytes = item.read_file(0x1200)
        icon_base64 = base64.b64encode(icon_bytes).decode("ascii")
    except KeyError:
        icon_base64 = None

    system_version = sfo.get("SYSTEM_VER")

    return PackageInfo(
        path=Path(file_path),
        size_bytes=os.path.getsize(file_path),
        title=sfo.get("TITLE"),
        content_id=item.get_content_id(),
        app_version=sfo.get("APP_VER"),
        system_version=format_system_version(system_version) if system_version else None,
        category=ContentType(sfo.get("CATEGORY")),
        icon_base64=icon_base64,
    )


def enumerate_package_files(directory: str | Path) -> Generator[PackageInfo, None, None]:
    for current, dirs, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(current, file)

            if not os.path.isfile(file_path):
                continue

            with contextlib.suppress(Exception):
                with Package.open(file_path) as pkg:
                    if not pkg.is_package():
                        continue

                    package_info = load_package_info(file_path, pkg)
                    yield package_info

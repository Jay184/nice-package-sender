from typing import Any
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
import re

from .sfo import ContentType


@dataclass
class PackageInfo:
    path: Path
    size_bytes: int
    title: str
    content_id: str
    app_version: str | None
    system_version: str | None
    category: ContentType
    icon_base64: str | None

    @cached_property
    def content_id_parts(self) -> tuple[str | Any, ...]:
        pattern = r'(((EP|UP|JP|HP|IP)(\d{4}))-((CUSA(\d{5}))_00))-(.{16})'
        return re.search(pattern, self.content_id).groups()

    @property
    def service_id(self) -> str:
        return self.content_id_parts[0]

    @property
    def service_id_prefix(self) -> str:
        return self.content_id_parts[1]

    @property
    def service_id_region(self) -> str:
        return self.content_id_parts[2]

    @property
    def service_id_number(self) -> int:
        return int(self.content_id_parts[3])

    @property
    def np_title_id(self) -> str:
        return self.content_id_parts[4]

    @property
    def product_code(self) -> str:
        return self.content_id_parts[5]

    @property
    def product_code_number(self) -> int:
        return int(self.content_id_parts[6])

    @property
    def entitlement_label(self) -> str:
        return self.content_id_parts[7]

from functools import lru_cache, cached_property
from pathlib import Path
from urllib.parse import quote

from pydantic import BaseModel, Field, SecretStr, DirectoryPath, AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class PackageSource(BaseModel):
    enabled: bool = True
    name: str
    base_url: AnyHttpUrl


class InternalPackageSourceSettings(BaseModel):
    enabled: bool = True
    base_url: AnyHttpUrl
    mount_point: str = "/packages"
    package_dir: DirectoryPath

    @cached_property
    def package_base_url(self) -> str:
        mount_point = self.mount_point.strip("/")
        return str(self.base_url) + mount_point

    def build_package_url(self, relative_path: str | Path) -> str:
        rel = Path(relative_path).as_posix().lstrip("/")
        encoded_rel = "/".join(quote(part) for part in rel.split("/"))
        return f"{self.package_base_url}/{encoded_rel}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="NICE_PACKAGE_SENDER_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    storage_secret: SecretStr
    internal_source: InternalPackageSourceSettings
    external_sources: list[PackageSource] = Field(default_factory=list)


def get_settings(data: dict | None = None) -> Settings:
    data = data or {}
    return Settings.model_validate(data)

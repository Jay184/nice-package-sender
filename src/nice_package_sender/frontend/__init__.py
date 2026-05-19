from nicegui import app, ui
from nice_package_sender import Settings

from .home import home_page


async def main_page(settings: Settings) -> None:
    if settings.internal_source.enabled:
        media_mount = settings.internal_source.mount_point.strip("/")

        app.add_media_files(
            f"/{media_mount}",
            settings.internal_source.package_dir,
        )

    ui.sub_pages({
        "/": lambda: home_page(settings),
    }).classes("w-full")

from pathlib import Path
import secrets

from dotenv import set_key, load_dotenv
from cyclopts import App
from nicegui import ui
import questionary

from .frontend import main_page
from .config import get_settings

load_dotenv()
app = App()


@app.command()
def gen_storage_secret(
    env_file: Path = Path(".env"),
    yes: bool = False,
) -> None:
    if not yes and not questionary.confirm("Generate a new storage secret?", default=False).ask():
        print("Aborted.")
        return

    env_file.touch(exist_ok=True)
    secret = secrets.token_urlsafe(32)
    set_key(str(env_file), "NICE_PACKAGE_SENDER_STORAGE_SECRET", secret)
    print("Storage secret generated.")


@app.default
def main(
    host: str | None = None,
    port: int | None = None,
    native: bool = False,
    storage_secret: str | None = None,
    public_base_url: str | None = None,
    package_dir: str | None = None,
) -> None:
    """Start the GUI."""
    settings = get_settings({
        "storage_secret": storage_secret,
        "internal_source": {
            "base_url": public_base_url,
            "package_dir": package_dir
        },
    })

    ui.run(
        host=host,
        port=port,
        root=lambda: main_page(settings),
        title="Nice Package Sender",
        native=native,
        reload=False,
        storage_secret=settings.storage_secret or "secret",
        dark=True,
    )

from typing import Any
import contextlib
import json

import httpx
from nicegui import ui, app
from nice_package_sender import (
    Settings,
    RemotePackageInstaller,
    PackageInfo,
    SFOContentType as ContentType,
    enumerate_package_files,
    format_size,
    is_http_url,
    fix_hex_json,
)


CONTENT_TYPE_LABELS = {
    ContentType.AC: "Add-on",
    ContentType.BD: "Blu-ray",
    ContentType.GD: "Game",
    ContentType.GP: "Patch",
    ContentType.SD: "Save Data",
    ContentType.GDK: "App",
}


CONTENT_TYPE_DESCRIPTIONS = {
    ContentType.AC: "Additional content such as themes or DLC",
    ContentType.GD: "Full digital game application",
    ContentType.GP: "Game update / patch",
    ContentType.GDK: "Video Service Web App",
    # TODO add the rest as needed
}


async def install_package(file_url: str, remote_address: str, state: dict[str, Any], *, track_progress: bool = True) -> None:
    installer = RemotePackageInstaller(remote_address)

    try:
        resp = await installer.install(file_url)
    except (
        httpx.ReadError,
        httpx.ReadTimeout,
        httpx.ConnectTimeout,
        httpx.RemoteProtocolError,
    ):
        # This will happen if the app is not in the foreground at the moment.
        ui.notification(
            f"Can't connect to system at {remote_address}",
            type="negative",
        )
        state["installing"] = False
        return

    data = json.loads(fix_hex_json(resp.text))  # { "status": "success", "task_id": int, "title": str }

    # Show notification based on the result
    if data.get("status") == "fail":
        error = data.get("error") or data.get("error_code")

        ui.notification(
            f"Failed to install title: {error}",
            type="negative",
        )
        state["installing"] = False
        return

    title = data.get("title")
    ui.notification(
        f"Installing \"{title}\" to {remote_address}",
        type="positive",
    )

    if not track_progress:
        return

    task_id = data.get("task_id")
    state["progress"] = 0.0
    state["installing"] = True
    state["task_id"] = task_id

    async def update_progress() -> None:
        try:
            progress_resp = await installer.task_progress(task_id)
        except (
            httpx.ReadError,
            httpx.ReadTimeout,
            httpx.ConnectTimeout,
            httpx.RemoteProtocolError,
        ):
            return  # This will happen if the app is not in the foreground

        # Example data: {'status': 'success', 'bits': 394, 'error': 0, 'length': 31061508096, 'transferred': 45613056, 'length_total': 31061508096, 'transferred_total': 45613056, 'num_index': 1, 'num_total': 1, 'rest_sec': 4146, 'rest_sec_total': 4146, 'preparing_percent': 100, 'local_copy_percent': 100}
        progress_data = json.loads(fix_hex_json(progress_resp.text))

        if progress_data["length_total"] > 0:
            progress = progress_data["transferred_total"] / progress_data["length_total"]
            state["progress"] = progress

            if progress > 0.99:
                state["progress"] = 1.0
                state["task_id"] = None
                progress_timer.cancel()

    progress_timer = ui.timer(2.0, update_progress, active=True)


def package_chips(info: PackageInfo) -> None:
    label = CONTENT_TYPE_LABELS.get(info.category, info.category.value.upper())
    desc = CONTENT_TYPE_DESCRIPTIONS.get(info.category, "Unknown")

    ui.chip(label) \
        .props("dense color=primary outline") \
        .tooltip(desc) \
        .classes("text-xs px-2 py-0 min-h-0 opacity-80")

    if info.app_version:
        ui.chip(f"v{info.app_version.lstrip('0')}") \
            .props("dense color=secondary outline") \
            .classes("text-xs px-2 py-0 min-h-0 opacity-80")

    with contextlib.suppress(Exception):
        region = info.service_id_region
        ui.chip(region) \
            .props("dense color=grey outline") \
            .tooltip("Region") \
            .classes("text-xs px-2 py-0 min-h-0 opacity-80")

    if info.system_version:
        ui.chip(f"FW {info.system_version}") \
            .props("dense outline") \
            .tooltip("Required system version") \
            .classes("text-xs px-2 py-0 min-h-0 opacity-80")


def package_item(info: PackageInfo, package_url: str, address_input: ui.input) -> None:
    state = {
        "installing": False,
        "progress": 0.0,
        "task_id": None,
    }

    with ui.card().classes("w-full p-3 rounded-2xl shadow-sm"):
        with ui.row().classes("items-center w-full gap-4"):
            if info.icon_base64:
                ui.image(f"data:image/png;base64,{info.icon_base64}") \
                    .classes("w-14 h-14 rounded-lg shrink-0")

            with ui.column().classes("flex-1 min-w-0 gap-1"):
                ui.label(info.title or info.path.name) \
                    .tooltip(info.content_id) \
                    .classes("font-semibold truncate w-full")

                ui.label(info.path.name) \
                    .classes("text-xs text-gray-500 truncate w-full")

                with ui.row().classes("gap-1 flex-wrap"):
                    package_chips(info)

            with ui.column().classes("items-end shrink-0 w-40"):
                ui.button(
                    f"Install ({format_size(info.size_bytes)})",
                    on_click=lambda: install_package(package_url, address_input.value, state),
                ).classes("w-full whitespace-nowrap").bind_enabled_from(
                    address_input,
                    "value",
                    lambda v: bool(v) and is_http_url(v),
                )

        ui.linear_progress(show_value=False) \
            .classes("w-full") \
            .bind_value_from(state, "progress") \
            .bind_visibility_from(state, "installing") \
            .on_value_change(lambda e: e.value > 0.99 and e.sender.props("color=green"))


async def connection_panel() -> ui.input:
    with ui.card().classes("w-full p-4"):
        ui.label("Connection").classes("text-lg font-semibold")
        return ui.input("PS4 HTTP Address", placeholder="http://192.168.2.123").classes("w-full").bind_value(app.storage.user, "ip_address")


def package_list(settings: Settings, address_input: ui.input):
    package_dir = settings.internal_source.package_dir

    for info in enumerate_package_files(package_dir):
        relative_path = info.path.relative_to(package_dir)
        url = settings.internal_source.build_package_url(relative_path)
        package_item(info, url, address_input)


async def home_page(settings: Settings) -> None:
    with ui.column().classes("w-full max-w-3xl mx-auto gap-4 mt-4"):
        address_input = await connection_panel()

        # TODO allow external sources

        if settings.internal_source.enabled:
            package_list(settings, address_input)

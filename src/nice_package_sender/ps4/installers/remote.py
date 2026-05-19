import enum
import httpx


DEFAULT_PORT = 12800


class TaskSubTypes(int, enum.Enum):
    game = 6
    additional_content = 7
    patch = 8
    license = 9


class RemotePackageInstaller:
    port = DEFAULT_PORT

    def __init__(self, address: str):
        self.address = address.rstrip("/")
        self._client = httpx.AsyncClient()

    async def close(self):
        await self._client.aclose()

    async def exists(self, title_id: str) -> httpx.Response:
        return await self._request("/api/is_exists", title_id=title_id)

    async def install(self, *packages: str) -> httpx.Response:
        return await self._request("/api/install", type="direct", packages=packages)

    async def install_cdn(self, url: str) -> httpx.Response:
        return await self._request("/api/install", type="ref_pkg_url", url=url)

    async def uninstall_game(self, title_id: str) -> httpx.Response:
        return await self._request("/api/uninstall_game", title_id=title_id)

    async def uninstall_patch(self, title_id: str) -> httpx.Response:
        return await self._request("/api/uninstall_patch", title_id=title_id)

    async def uninstall_additional_content(self, content_id: str) -> httpx.Response:
        return await self._request("/api/uninstall_ac", content_id=content_id)

    async def uninstall_theme(self, content_id: str) -> httpx.Response:
        return await self._request("/api/uninstall_theme", content_id=content_id)

    async def start_task(self, task_id: int) -> httpx.Response:
        return await self._request("/api/start_task", task_id=task_id)

    async def stop_task(self, task_id: int) -> httpx.Response:
        return await self._request("/api/stop_task", task_id=task_id)

    async def pause_task(self, task_id: int) -> httpx.Response:
        return await self._request("/api/pause_task", task_id=task_id)

    async def resume_task(self, task_id: int) -> httpx.Response:
        return await self._request("/api/resume_task", task_id=task_id)

    async def unregister_task(self, task_id: int) -> httpx.Response:
        return await self._request("/api/unregister_task", task_id=task_id)

    async def remove_task(self, task_id: int) -> httpx.Response:
        return await self.unregister_task(task_id)

    async def task_progress(self, task_id: int) -> httpx.Response:
        return await self._request("/api/get_task_progress", task_id=task_id)

    async def find_task(self, content_id: str, sub_type: TaskSubTypes) -> httpx.Response:
        return await self._request(
            "/api/find_task",
            content_id=content_id,
            sub_type=sub_type.value
        )

    async def _request(self, resource_url: str, **data) -> httpx.Response:
        url = f"{self.address}:{self.port}{resource_url}"
        response = await self._client.post(url, json=data)
        return response

from urllib.parse import urlparse
import re
import contextlib


def format_size(num, suffix="B") -> str:
    for unit in ["", "K", "M", "G", "T", "P"]:
        if abs(num) < 1024.0:
            return f"{num:3.2f} {unit}{suffix}"
        num /= 1024.0

    return f"{num:.2f} Y{suffix}"


def is_http_url(value: str) -> bool:
    with contextlib.suppress(Exception):
        result = urlparse(value)
        return result.scheme in ('http', 'https') and bool(result.netloc)
    return False


def fix_hex_json(text: str) -> str:
    # convert 0x... to decimal numbers
    def repl(match):
        return str(int(match.group(0), 16))

    return re.sub(r'0x[0-9a-fA-F]+', repl, text)

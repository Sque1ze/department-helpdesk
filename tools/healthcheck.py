"""Перевірити /health сервісу й повернути результат кодом завершення."""

import argparse
import sys
from urllib.error import URLError
from urllib.request import urlopen


def main() -> int:
    parser = argparse.ArgumentParser(description="Перевірка живості Department Helpdesk")
    parser.add_argument("url", help="Основна адреса сервісу")
    args = parser.parse_args()
    url = args.url.rstrip("/") + "/health"
    try:
        with urlopen(url, timeout=3) as response:
            if response.status == 200:
                return 0
    except (URLError, ValueError, OSError) as error:
        print(f"{url} — {error}", file=sys.stderr)
        return 1
    print(f"{url} — очікувався HTTP 200", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())

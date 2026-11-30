import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from urllib.parse import urlsplit

def check_url(url):
    parsed_url = urlsplit(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        print(f"{url} -> Invalid URL: only HTTP and HTTPS URLs are allowed")
        return 1
    try:
        # Scheme is restricted to HTTP and HTTPS above.
        with urlopen(url, timeout=10) as response:  # nosec B310
            print(f"{url} -> HTTP {response.status}")
        return 0
    except HTTPError as error:
        print(f"{url} -> HTTP error: {error.code}")
    except TimeoutError as error:
        print(f"{url} -> Timeout: {error}")
    except URLError as error:
        print(f"{url} -> Network error: {error.reason}")

    return 1

urls = sys.argv[1:]

if not urls:
    print(f"Usage: {sys.argv[0]} URL [URL ...]")
    raise SystemExit(2)

exit_code = 0

for url in urls:
    if check_url(url) != 0:
        exit_code = 1

raise SystemExit(exit_code)

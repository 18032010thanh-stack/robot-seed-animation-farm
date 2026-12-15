"""Retrieve only exact approved output files, without SDK automatic log export."""
from pathlib import Path
from urllib.parse import urlsplit


def download_allowlisted(api, kernel, destination, filenames, maximum_file_bytes=4_000_000):
    from kaggle.api.kaggle_api_extended import ApiListKernelSessionOutputRequest
    import requests
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    allowed = set(filenames)
    if not allowed or any(Path(name).name != name for name in allowed):
        raise ValueError("Output names must be an explicit basename allowlist")
    owner, slug, version = api.parse_kernel_string(kernel)
    found = set()
    page_token = None
    for _ in range(3):
        with api.build_kaggle_client() as client:
            request = ApiListKernelSessionOutputRequest()
            request.user_name, request.kernel_slug = owner, slug
            if version:
                request.version_label = api._kernel_version_label(version)
            api._set_paging(request, 20, page_token, None)
            response = client.kernels.kernels_api_client.list_kernel_session_output(request)
        for item in response.files or []:
            if item.file_name not in allowed or item.file_name in found:
                continue
            if urlsplit(item.url).scheme != "https":
                raise ValueError("The service returned a non-HTTPS output URL")
            path = destination / item.file_name
            received = 0
            with requests.get(item.url, stream=True, timeout=60) as download:
                download.raise_for_status()
                with path.open("wb") as output:
                    for chunk in download.iter_content(65536):
                        received += len(chunk)
                        if received > maximum_file_bytes:
                            raise ValueError("Allowlisted output exceeded its bounded size")
                        output.write(chunk)
            found.add(item.file_name)
        # response.log is intentionally never written, printed or exported.
        page_token = response.next_page_token
        if found == allowed or not page_token:
            break
    return sorted(found)

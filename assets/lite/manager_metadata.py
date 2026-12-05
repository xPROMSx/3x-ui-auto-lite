"""Render the manager version and default source ref from the source script."""
import re


def render(source, version, ref='latest'):
    if version != '(dev)' and not re.fullmatch(r'v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version):
        raise ValueError('Invalid manager version')
    if ref != 'latest' and not re.fullmatch(r'[0-9a-f]{40}', ref):
        raise ValueError('Invalid manager default ref')
    for pattern, replacement in (
        (r"^MANAGER_VERSION='\(dev\)'$", f"MANAGER_VERSION='{version}'"),
        (r'^PROJECT_REF="\$\{XRAY_AUTO_REF:-latest\}"$', f'PROJECT_REF="${{XRAY_AUTO_REF:-{ref}}}"'),
    ):
        source, count = re.subn(pattern, lambda _: replacement, source, flags=re.MULTILINE)
        if count != 1:
            raise ValueError('Unexpected manager metadata contract')
    return source

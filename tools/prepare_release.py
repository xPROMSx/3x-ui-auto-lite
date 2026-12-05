"""Build reproducible release assets from a tagged commit without publishing."""
# Copyright (C) 2026 xPROMSx contributors
# SPDX-License-Identifier: GPL-3.0-only
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.PIPE)


def prepare(tag, commit, output):
    if not re.fullmatch(r'v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', tag):
        raise ValueError('Expected a stable vMAJOR.MINOR.PATCH tag')
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Expected an exact lowercase 40-hex commit SHA')
    if git('rev-parse', '--verify', f'refs/tags/{tag}^{{commit}}').decode().strip() != commit:
        raise ValueError('Release tag does not match the selected commit')
    source = git('show', f'{commit}:xray-latest.sh').decode()
    renderer = git('show', f'{commit}:assets/lite/manager_metadata.py').decode()
    namespace = {}
    exec(compile(renderer, 'manager_metadata.py', 'exec'), namespace)
    asset = namespace['render'](source, tag, commit).encode()
    subprocess.run(['bash', '-n'], input=asset, check=True, capture_output=True)
    for override, expected in (('', commit), ('v1.2.3', 'v1.2.3')):
        result = subprocess.run(['bash', '-c', 'source /dev/stdin; printf %s "$PROJECT_REF"'],
                                input=asset, env={**os.environ, 'XRAY_AUTO_REF': override},
                                capture_output=True, check=True)
        if result.stdout.decode() != expected:
            raise ValueError('Release asset ref override failed')
    output = Path(output)
    output.mkdir(mode=0o700)
    try:
        (output / 'xray-latest.sh').write_bytes(asset)
        digest = hashlib.sha256(asset).hexdigest()
        (output / 'xray-latest.sh.sha256').write_text(f'{digest}  xray-latest.sh\n')
    except Exception:
        for name in ('xray-latest.sh', 'xray-latest.sh.sha256'):
            (output / name).unlink(missing_ok=True)
        output.rmdir()
        raise
    print(f'Release: {tag}\nSource: {commit}\nSHA-256: {digest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('commit')
    parser.add_argument('output')
    args = parser.parse_args()
    try:
        prepare(args.tag, args.commit, args.output)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f'Release preparation failed: {error}', file=sys.stderr)
        sys.exit(1)

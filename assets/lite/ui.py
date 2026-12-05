"""Small terminal UI helpers shared by the LITE Python screens."""
import os
import sys


def color_enabled(stream=None):
    stream = stream or sys.stdout
    return stream.isatty() and os.environ.get('TERM', 'dumb') != 'dumb' and 'NO_COLOR' not in os.environ


def paint(value, code, stream=None):
    value = str(value)
    return f'\033[{code}m{value}\033[0m' if color_enabled(stream) else value


def title(value):
    print()
    print(paint(f'  {value}', '38;5;166;1'))
    rule()


def rule():
    print(paint('  ' + '─' * 58, '38;5;166'))


def step(value):
    print(paint(f'  ▸ {value}', '38;5;166;1'), flush=True)


def ok(value):
    print(paint(f'  ✓ {value}', '32;1'), flush=True)


def warn(value, stream=None):
    print(paint(f'  ! {value}', '33;1', stream), file=stream or sys.stdout, flush=True)


def error(value, stream=None):
    stream = stream or sys.stderr
    print(paint(f'  ✗ {value}', '31;1', stream), file=stream, flush=True)


def muted(value):
    return paint(value, '2')

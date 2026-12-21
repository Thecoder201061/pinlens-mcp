#!/bin/sh
cd "$(dirname "$0")" || exit 1
exec uv run --no-config --no-project --python 3.12 --with . python -I -m pinroom

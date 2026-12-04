#!/usr/bin/env bash
# Deploys public/ to https://guzerchuk.site/demo/goldenbeauty/
exec "$(dirname "$0")/../deploy.sh" goldenbeauty "$@"

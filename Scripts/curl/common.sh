#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"
BASE_URL="${BASE_URL%/}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STATE_FILE="${STATE_FILE:-/tmp/patterns2026_recipe_cleanup.env}"

# Проверить наличие jq для разбора JSON-ответов API.
require_jq() {
    if ! command -v jq >/dev/null 2>&1; then
        echo "Для запуска демонстрации требуется jq." >&2
        exit 1
    fi
}

# Проверить, что подготовительный скрипт уже сохранил коды демо-сущностей.
require_state() {
    if [[ ! -f "$STATE_FILE" ]]; then
        echo "Не найден файл состояния $STATE_FILE. Сначала запустите 00_prepare_demo.sh." >&2
        exit 1
    fi
    # shellcheck disable=SC1090
    source "$STATE_FILE"
}

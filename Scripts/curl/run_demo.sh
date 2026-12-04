#!/usr/bin/env bash

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_jq

ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
OUTPUT_FILE="${OUTPUT_FILE:-$ROOT_DIR/Docs/curl_recipe_cleanup.txt}"
LOG_FILE="${LOG_FILE:-$ROOT_DIR/Docs/cleanup_logs.txt}"

trap 'rm -f "$STATE_FILE"' EXIT

{
    echo "# Демонстрация очистки состава рецептов при удалении номенклатуры"
    echo "# Дата: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "# API: $BASE_URL"
    echo

    "$SCRIPT_DIR/00_prepare_demo.sh"
    echo

    "$SCRIPT_DIR/01_get_recipes.sh"
    echo

    "$SCRIPT_DIR/02_delete_nomenclature.sh"
    echo

    "$SCRIPT_DIR/03_get_recipes_after.sh"
    echo

    echo "== Журнал операции =="
    echo "GET $BASE_URL/api/log (фильтр по демо-номенклатуре)"

    # shellcheck disable=SC1090
    source "$STATE_FILE"
    curl -sS "$BASE_URL/api/log" \
        | jq -r \
            --arg name "$NOMENCLATURE_NAME" \
            --arg code "$NOMENCLATURE_CODE" \
            '.[] | select(
                (.subsystem == "storage_service" or .subsystem == "recipe_cleanup")
                and ((.message | contains($name)) or (.message | contains($code)))
            ) | "\(.period) | \(.subsystem) | \(.level) | \(.message)"' \
        | tee "$LOG_FILE"
} | tee "$OUTPUT_FILE"

echo
echo "Транскрипт сохранен в $OUTPUT_FILE"
echo "Логи очистки сохранены в $LOG_FILE"

#!/usr/bin/env bash

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_jq

echo "== Подготовка демонстрационных данных =="
echo "API: $BASE_URL"

group_code="$(curl -sS "$BASE_URL/api/entity/group_model" | jq -r '.[0].unique_code')"
range_code="$(curl -sS "$BASE_URL/api/entity/range_model" | jq -r '.[0].unique_code')"

if [[ -z "$group_code" || "$group_code" == "null" || -z "$range_code" || "$range_code" == "null" ]]; then
    echo "Не удалось получить группу или единицу измерения для номенклатуры." >&2
    exit 1
fi

stamp="$(date +%s)"
nomenclature_name="Демо-номенклатура для очистки $stamp"
receipt_name="Демо-рецепт для очистки $stamp"

nomenclature_payload="$(jq -n \
    --arg name "$nomenclature_name" \
    --arg group_code "$group_code" \
    --arg range_code "$range_code" \
    '{name: $name, group_code: $group_code, range_code: $range_code}')"

nomenclature_response="$(curl -sS -X POST "$BASE_URL/api/entity/nomenclature_model" \
    -H "Content-Type: application/json" \
    -d "$nomenclature_payload")"
nomenclature_code="$(echo "$nomenclature_response" | jq -r '.unique_code')"

if [[ -z "$nomenclature_code" || "$nomenclature_code" == "null" ]]; then
    echo "Не удалось создать номенклатуру: $nomenclature_response" >&2
    exit 1
fi

receipt_payload="$(jq -n \
    --arg name "$receipt_name" \
    --arg item "$nomenclature_code" \
    '{name: $name, comments: "Демонстрация очистки состава", items: [$item]}')"

receipt_response="$(curl -sS -X POST "$BASE_URL/api/entity/receipt_model" \
    -H "Content-Type: application/json" \
    -d "$receipt_payload")"
receipt_code="$(echo "$receipt_response" | jq -r '.unique_code')"

if [[ -z "$receipt_code" || "$receipt_code" == "null" ]]; then
    echo "Не удалось создать рецепт: $receipt_response" >&2
    exit 1
fi

cat > "$STATE_FILE" <<EOF
NOMENCLATURE_CODE="$nomenclature_code"
RECEIPT_CODE="$receipt_code"
NOMENCLATURE_NAME="$nomenclature_name"
RECEIPT_NAME="$receipt_name"
EOF

echo "Создана номенклатура: $nomenclature_name ($nomenclature_code)"
echo "Создан рецепт: $receipt_name ($receipt_code)"
echo "Состояние сохранено в $STATE_FILE"

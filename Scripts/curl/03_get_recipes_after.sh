#!/usr/bin/env bash

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_jq
require_state

echo "== Список рецептов после удаления номенклатуры =="
echo "GET $BASE_URL/api/entity/receipt_model"

curl -sS "$BASE_URL/api/entity/receipt_model" \
    | jq --arg code "$RECEIPT_CODE" 'map(select(.unique_code == $code)) | map({unique_code, name, items, brutto, netto})'

echo
echo "== Проверка, что номенклатура удалена =="
echo "GET $BASE_URL/api/entity/nomenclature_model/$NOMENCLATURE_CODE"

curl -sS -o /dev/null -w 'HTTP %{http_code}\n' \
    "$BASE_URL/api/entity/nomenclature_model/$NOMENCLATURE_CODE"

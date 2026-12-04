#!/usr/bin/env bash

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_jq
require_state

echo "== Список рецептов до удаления номенклатуры =="
echo "GET $BASE_URL/api/entity/receipt_model"

curl -sS "$BASE_URL/api/entity/receipt_model" \
    | jq 'map({unique_code, name, items, brutto, netto})'

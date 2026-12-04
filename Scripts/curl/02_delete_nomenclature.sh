#!/usr/bin/env bash

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_state

echo "== Удаление номенклатуры =="
echo "DELETE $BASE_URL/api/entity/nomenclature_model/$NOMENCLATURE_CODE"

curl -sS -X DELETE "$BASE_URL/api/entity/nomenclature_model/$NOMENCLATURE_CODE" \
    -w '\nHTTP %{http_code}\n'

#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/../../.."
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
batch4_blender=/home/txc_king/.local/bin/blender
batch4_python=/home/txc_king/.venvs/latticerun-vllm/bin/python
"$batch4_blender" -b -t 4 --python-exit-code 1 --python .local/scripts/batch4/build_fy_v3.py > .local/scripts/batch4/build_fy_v3.log 2>&1
"$batch4_blender" -b -t 4 --python-exit-code 1 --python .local/scripts/batch4/audit_batch4.py > .local/scripts/batch4/audit.log 2>&1
/home/txc_king/.dotnet/dotnet run --project .local/scripts/batch4/runtime/Batch4Smoke.csproj -c Release > .local/scripts/batch4/runtime_smoke.log 2>&1
"$batch4_python" .local/scripts/batch4/check_features_scale.py
"$batch4_blender" -b -t 4 --python-exit-code 1 --python .local/scripts/batch4/check_v3_fy.py > .local/scripts/batch4/check_v3_fy.log 2>&1
"$batch4_blender" -b -t 4 --python-exit-code 1 --python .local/scripts/batch4/render_batch4.py -- --fy-only > .local/scripts/batch4/render_fy_v3.log 2>&1
"$batch4_blender" -b -t 4 --python-exit-code 1 --python .local/scripts/batch4/render_scale_comparison.py > .local/scripts/batch4/render_scale.log 2>&1
"$batch4_python" .local/scripts/batch4/compose_scale_comparison.py
"$batch4_python" .local/scripts/batch4/compose_batch4.py
"$batch4_python" .local/scripts/batch4/verify_batch4.py
"$batch4_python" .local/scripts/batch4/report_batch4.py

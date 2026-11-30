#!/bin/bash
# Run the probe on every model, then score the outputs. Submit from probe/:
#   sbatch slurm/run_probe.sbatch              (dev split)
#   SPLIT=eval sbatch slurm/run_probe.sbatch
# Set PY and the model folders below for your own system.
#SBATCH --job-name=ragprobe
#SBATCH --partition=nsfq
#SBATCH --gres=gpu:h100:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/%x-%j.log
set -euo pipefail
unset PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUDA_HOME=${CUDA_HOME:-/opt/ohpc/pub/apps/nvidia/nvhpc/24.11/Linux_x86_64/24.11/cuda/12.6}
PY=${PY:-$HOME/venvs/qjudge/bin/python}
QWEN=${QWEN:-/scratch/cmpe261-fa26/$USER/arena/models/Qwen2.5-7B-Instruct}
PHI=${PHI:-$HOME/qjudge/models/base/Phi-4-mini-instruct}
GRANITE=${GRANITE:-$HOME/qjudge/models/base/granite-3.3-8b-instruct}
SPLIT=${SPLIT:-dev}

cd "$SLURM_SUBMIT_DIR"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
"$PY" -m unittest test_probe
"$PY" run_probe.py --split "$SPLIT" --name qwen2.5-7b --model "$QWEN"
"$PY" run_probe.py --split "$SPLIT" --name phi-4-mini --model "$PHI"
"$PY" run_probe.py --split "$SPLIT" --name granite-3.3-8b --model "$GRANITE"
"$PY" analyze.py --split "$SPLIT"

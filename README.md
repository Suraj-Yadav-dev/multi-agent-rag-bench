# Autonomous Multi-Agent Orchestration & RAG Benchmark

Framework-agnostic benchmark comparing RAG and multi-agent topologies (**Single RAG**, **Supervisor + Hybrid**, **Graph + Verifier**) across retrieval quality, citation grounding, tool/budget health, latency, and cost.

## Quick Start

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
python scripts/ingest.py
python scripts/run_benchmark.py --config configs/runs/single_rag.yaml
python scripts/run_benchmark.py --config configs/runs/supervisor_hybrid.yaml
python scripts/run_benchmark.py --config configs/runs/graph_verified.yaml
python scripts/compare_runs.py
pytest -v
# SmartMill Uganda

Physics-based, uncertainty-aware monitoring for small-to-medium rural maize mills.
Reference Site A: 22 kW hammer mill, 15 kW dehuller, 0.75 kW blower (three-phase, 380 V).

## What this is

A rebuild of the earlier SmartMill prototype, with a documented engineering process.
Every parameter carries a source tag (PLATE, MEASURED, CATALOGUE, LITERATURE, DERIVED,
ASSUMED, PHOTO) and an uncertainty. The system refuses untagged values.

See `DEVELOPMENT_PLAN.md` for the phased plan and `HANDOFF.md` for the field evidence.

## Install

Requires Python 3.10+ (3.12 recommended).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install

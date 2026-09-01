# AeroΔ — SIH26054 · one-command interface
#
#   make install     install Python (uv) + Node deps
#   make data        regenerate fast dashboard data (run · validation · robustness · edge)
#   make thermal     train + export the FNO thermal field  (~5 min, CPU)
#   make coupling    train + certify the bounded neural coupling
#   make benchmark   AeroΔ vs static red-line vs LSTM baseline
#   make conformal   split-conformal RUL band calibration
#   make can         replay a scenario through a virtual CAN bus (HIL-lite)
#   make fleet       regenerate the fleet digital-thread snapshot
#   make all-data    data + thermal
#   make api         start the live streaming API   → 127.0.0.1:8008
#   make dev         start the dashboard            → 127.0.0.1:5173
#   make verify      run the CLI vertical slice + typecheck the UI
#
# Demo: `make api` in one terminal, `make dev` in another, then open the URL.

UV  ?= uv
NPM ?= npm

.PHONY: install data thermal all-data api dev verify coupling benchmark conformal can fleet

install:
	$(UV) sync
	$(NPM) --prefix ui install

data:
	$(UV) run scripts/export_run.py
	$(UV) run scripts/validate.py
	$(UV) run scripts/robustness.py
	$(UV) run scripts/benchmark_edge.py
	$(UV) run scripts/export_fleet.py

thermal:
	$(UV) run scripts/train_fno.py

coupling:
	$(UV) run scripts/train_coupling.py

benchmark:
	$(UV) run scripts/benchmark_baselines.py

conformal:
	$(UV) run scripts/conformal_rul.py

can:
	$(UV) run scripts/can_replay.py

fleet:
	$(UV) run scripts/export_fleet.py

all-data: data thermal

api:
	$(UV) run uvicorn server.app:app --host 127.0.0.1 --port 8008

dev:
	$(NPM) --prefix ui run dev

verify:
	$(UV) run scripts/run_vertical_slice.py
	$(NPM) --prefix ui run build

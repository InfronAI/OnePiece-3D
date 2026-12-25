# All normal targets use only the local, hash-checked original assets.
PYTHON ?= python3.11
CXX := clang++
CXXFLAGS := -std=c++17 -O3 -Wall -Wextra -Wno-unused-parameter -fobjc-arc
PRESET ?= slow
REFERENCE ?= reference/BV1MBmdzrEgv.mp4

.PHONY: all native preview test assets anime render guides print verify compare catalog report timeline release remix dub
all: native
	$(PYTHON) scripts/collect.py
	$(PYTHON) scripts/produce.py all
	$(PYTHON) scripts/finish.py all
	$(PYTHON) scripts/guides.py
	$(PYTHON) scripts/screening.py --preset $(PRESET)
	$(PYTHON) scripts/dub.py
	$(PYTHON) scripts/nle.py
	$(PYTHON) scripts/produce.py catalog --index-only
	$(PYTHON) scripts/verify.py
	$(MAKE) report
	$(MAKE) test

native: build/film build/finish build/orchestra build/cadence

assets:
	$(PYTHON) scripts/collect.py
preview: build/film build/orchestra
	$(PYTHON) scripts/produce.py preview
render: build/film build/orchestra
	$(PYTHON) scripts/produce.py all
anime: native
	$(PYTHON) scripts/collect.py
	$(PYTHON) scripts/finish.py all
guides:
	$(PYTHON) scripts/guides.py
print:
	$(PYTHON) scripts/screening.py --preset $(PRESET)
	$(PYTHON) scripts/produce.py catalog --index-only
dub:
	$(PYTHON) scripts/dub.py
	$(PYTHON) scripts/nle.py
	$(PYTHON) scripts/produce.py catalog --index-only
remix:
	$(PYTHON) scripts/remix.py --pictures both
timeline:
	$(PYTHON) scripts/nle.py
catalog: timeline
	$(PYTHON) scripts/produce.py catalog
	$(MAKE) report
report:
	@if [ -f "$(REFERENCE)" ]; then \
	  $(PYTHON) scripts/compare.py --reference "$(REFERENCE)"; \
	else \
	  $(PYTHON) scripts/compare.py --levels-only; \
	fi
compare:
	$(PYTHON) scripts/compare.py --reference "$(REFERENCE)"
verify:
	$(PYTHON) scripts/verify.py
test: build/film build/geometry
	./build/geometry
	$(PYTHON) -m unittest discover -s tests
release: test
	$(PYTHON) scripts/release.py

build/film: engine/render.mm $(wildcard engine/*.hpp) Makefile
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $< -framework Metal -framework Foundation -o $@
build/geometry: tests/geometry.cpp $(wildcard engine/*.hpp) Makefile
	@mkdir -p build
	$(CXX) -Iengine -std=c++17 -O3 $< -o $@
build/finish: engine/finish.mm $(wildcard engine/*.hpp) Makefile
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $< -framework Metal -framework Foundation -o $@
build/orchestra: engine/orchestra.cpp Makefile
	@mkdir -p build
	$(CXX) -std=c++17 -O3 -Wall -Wextra $< -framework AudioToolbox -framework AudioUnit -framework CoreFoundation -o $@
build/cadence: engine/cadence.mm Makefile
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -mmacosx-version-min=15.4 $< -framework Foundation -framework VideoToolbox -framework CoreMedia -framework CoreVideo -o $@
build/deshutter: engine/deshutter.mm Makefile
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -mmacosx-version-min=15.4 $< -framework Foundation -framework VideoToolbox -framework CoreMedia -framework CoreVideo -o $@

# Optional third cut. No paid service or original-character re-generation.
.PHONY: performance performance-check performance-voice performance-screen performance-audio performance-mux performance-spot
performance: performance-voice
	$(MAKE) performance-check
	$(MAKE) performance-audio
	$(MAKE) performance-screen
	$(MAKE) performance-mux

performance-voice:
	$(PYTHON) action/diction.py

build/v3/mechanics: action/mechanics.cpp $(wildcard engine/*.hpp)
	@mkdir -p build/v3
	$(CXX) -std=c++17 -O2 -Iengine $< -o $@

performance-check: build/v3/mechanics build/geometry
	STRAIT_RETAKE=3 build/v3/mechanics > build/v3/contacts.csv
	@mv build/v3/contacts.csv action/contacts.csv
	STRAIT_RETAKE=3 build/geometry

performance-audio:
	$(PYTHON) action/accent.py

performance-spot:
	@mkdir -p build/v3
	STRAIT_RETAKE=3 $(PYTHON) scripts/finish.py strait --first 610 --stop 686 --mute --flow --output build/v3/check.mp4

performance-screen:
	@mkdir -p build/v3
	STRAIT_RETAKE=3 $(PYTHON) scripts/finish.py strait --mute --flow --output build/v3/picture.mp4

performance-mux:
	$(PYTHON) action/edition.py
	$(PYTHON) action/preview.py
	$(PYTHON) action/compare.py
	$(PYTHON) action/compare.py --preview
	@if [ -f out/Strait_JP.mp4 ]; then $(PYTHON) scripts/produce.py catalog --index-only; fi

# Fourth cut: One Piece Admiral Edition (Aokiji / Kuzan vs Akainu / Sakazuki)
# integrating official Japanese voices (Takehito Koyasu & Fumihiko Tachiki) and Admiral visuals.
.PHONY: admiral admiral-voice admiral-plates admiral-screen admiral-mux
admiral: admiral-voice admiral-plates admiral-screen admiral-mux

admiral-voice:
	build/retake/cast/.venv/bin/python action/official_voice.py

admiral-plates: build/deshutter
	$(PYTHON) action/build_sakuga_takes.py

admiral-screen: build/finish build/cadence
	@mkdir -p build/v4
	STRAIT_RETAKE=5 $(PYTHON) scripts/finish.py strait --takes film/takes_sakuga --mute --flow --output build/v4/picture.mp4

admiral-mux:
	$(PYTHON) action/edition_op.py

# OnePiece Studio: Industrial 7-Stage Pipeline & Web UI Workbench (http://127.0.0.1:8787)
.PHONY: studio pipeline-sync
pipeline-sync:
	$(PYTHON) studio/build_pipeline_layout.py

studio: pipeline-sync
	$(PYTHON) studio/server.py --host 127.0.0.1 --port 8787



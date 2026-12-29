PY ?= .venv/bin/python
TOPIC ?=
P ?=
MODE ?= music

.PHONY: setup models music short stage stills test brand voices

setup:            ## system packages needed: ffmpeg, libegl1, libgl1, libfontconfig1
	python3 -m venv .venv
	$(PY) -m pip install -q -r requirements.txt

models:           ## Kokoro voice (Apache-2.0); Whisper downloads itself on first use
	mkdir -p models
	curl -L -o models/kokoro-v1.0.int8.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
	curl -L -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

music:            ## the owner's Drive folder (tracks are not stored in git)
	$(PY) -m gdown --folder "https://drive.google.com/drive/folders/1DigGY05pG3BF79e6FvLZmbhVxskSu2Gm" -O music

short:            ## make short TOPIC="John Stephen Akhwari" [MODE=narrated]
	@test -n "$(TOPIC)" || (echo 'usage: make short TOPIC="..."' && exit 1)
	$(PY) -m engine short --topic "$(TOPIC)" --mode $(MODE)

stage:            ## make stage S=render P=<slug>   (research script storyboard voice mix render qc publish)
	$(PY) -m engine $(S) --project $(P)

stills:           ## make stills P=<slug>
	$(PY) -m engine stills --project $(P)

brand:
	$(PY) brand/make_brand.py

test:
	$(PY) -m pytest -q tests

# Tools

Versions are the ones installed and used for the samples. Cost: $0 unless stated.

## Engine
| tool | version | purpose | licence | why |
|---|---|---|---|---|
| Python | 3.11.2 | language | PSF | one language for picture and audio; extends the existing repo |
| skia-python | 144.1 | 2D rendering | BSD-3 | fast anti-aliased vectors, blur, blend modes, text; no browser |
| FFmpeg | 5.1.9 (Debian) | encode, decode, probe | GPL build (LGPL core) | standard; used as a separate program |
| NumPy / SciPy | 2.4.6 / 1.17.1 | synthesis, filters | BSD | |
| opencv-python | 5.1.0.95 | cut-outs, outlines, blur | Apache-2.0 | |
| librosa | 0.11.0 | beat tracking | ISC | |
| soundfile / pyloudnorm | 0.14.0 / 0.2.0 | audio IO / LUFS | BSD-3 / MIT | |
| jsonschema | 4.26.0 | short.json validation | MIT | |
| requests | 2.34.2 | Wikipedia, LLM | Apache-2.0 | |
| kokoro-onnx + Kokoro-82M int8 | 0.7.0 / v1.0 | voice | MIT wrapper, Apache-2.0 model | best free quality with a commercial-friendly licence |
| espeakng-loader (eSpeak NG), phonemizer | 0.2.4 | phonemes used by Kokoro | GPL-3.0 | dependency; matters only if you redistribute the software |
| faster-whisper (+ CTranslate2 4.9.5, ONNX Runtime 1.32.0), Whisper `small` | 1.2.1 | word timestamps | MIT | local, accurate |
| Pillow / pytest | 13.0.0 / 9.2.0 | still sheets / tests | MIT-CMU / MIT | |
| gdown | 7.0.1 | fetch the Drive music | MIT | |

## Study
| yt-dlp | 2026.12.12 | download references (`web_embedded`/`mweb` clients; default client was bot-blocked) | Unlicense | |
|---|---|---|---|---|
| PySceneDetect | 0.7.4 | cut detection | BSD-3 | |

## Graphics engine comparison
| | Remotion | Motion Canvas | Manim | Python + Skia (chosen) |
|---|---|---|---|---|
| licence | source-available; free for individuals and teams up to 3, paid above ([licence](https://www.remotion.dev/docs/license/faq)); not OSI open source | MIT | MIT | BSD/MIT/Apache |
| fits these references (layered painted art, outlines, blur, particles, beat sync) | yes | yes | poorly, built for maths | yes |
| headless batch render | yes, needs Chromium | editor-first | yes | yes |
| reason not chosen | licence limit and browser weight | render workflow is tied to its editor | wrong tool | - |

## Voice comparison (listen: `samples/voices/`)
| engine | licence | cost | commercial use | note |
|---|---|---|---|---|
| Kokoro `am_michael` (default), `am_onyx`, `af_heart` | Apache-2.0 | $0 | yes | |
| Piper `en_US-ryan-high` | engine GPL-3.0; **this voice CC BY-NC-SA 4.0** | $0 | **no** | sample for comparison only |
| ElevenLabs | proprietary | free 10k credits/month; Starter $6/month | only paid plans (checked December 2026 summaries of their pricing and terms) | supported via `ELEVENLABS_API_KEY`; no sample, no key available |

## Services
| service | use | cost |
|---|---|---|
| Wikipedia API | research text | $0, CC BY-SA 4.0 |
| Optional OpenAI-compatible LLM | script drafting | $0 with local Ollama |
| Platform image model (used once by the building agent) | the sample artwork | not part of the engine; any image tool works with the documented prompts |

## Cost per video
$0 in software and API fees with local voice and code art. Machine time on 4 CPU cores: about 3 minutes per 30-55 s video at 60 fps. New painted art costs whatever your image tool charges (2-4 images per video).

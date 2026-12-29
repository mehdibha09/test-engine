from faster_whisper import WhisperModel
import json
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
for v in "Sktw77x2T0s XMWLmYrZRSA dElqN1jWfQ4 2tyr42rfzG0 baMwZD7Tink".split():
    segs,info=m.transcribe(f'{v}/a.wav',word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
    out=[dict(start=s.start,end=s.end,text=s.text,nsp=s.no_speech_prob,lp=s.avg_logprob,words=[(w.word,round(w.start,2),round(w.end,2),round(w.probability,2)) for w in s.words]) for s in segs]
    json.dump(dict(lang=info.language,p=info.language_probability,segs=out),open(f'{v}/asr.json','w'))
    print(v,info.language,round(info.language_probability,2),flush=True)
    for s in out:print(f"  {s['start']:6.2f}-{s['end']:6.2f} nsp={s['nsp']:.2f} lp={s['lp']:.2f} {s['text']}",flush=True)

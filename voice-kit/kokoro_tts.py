"""Local Kokoro TTS with word timestamps, same outputs as el_tts.py.
usage: python3 tools/kokoro_tts.py <project_dir> <text_file> [--voice af_heart] [--speed 1.0] [--gap 0.22]
Writes <project>/voice/{voice.wav,voiceover.wav,words.json}. One line of the text file = one synthesis chunk.
A line may end with '||' to add a dramatic 0.6 s pause after it.
"""
import os, sys, json, argparse, subprocess, re
import espeakng_loader as E
os.environ.setdefault('PHONEMIZER_ESPEAK_LIBRARY', E.get_library_path())
os.environ.setdefault('ESPEAK_DATA_PATH', E.get_data_path())
import numpy as np, soundfile as sf
from kokoro import KPipeline

ap = argparse.ArgumentParser(); ap.add_argument('proj'); ap.add_argument('text')
ap.add_argument('--voice', default='af_heart'); ap.add_argument('--speed', type=float, default=1.0); ap.add_argument('--gap', type=float, default=0.22)
a = ap.parse_args()
SR = 24000
pipe = KPipeline(lang_code='a')
lines = [l.strip() for l in open(a.text, encoding='utf-8').read().splitlines() if l.strip()]
audio, words, t = [np.zeros(int(0.15 * SR), dtype=np.float32)], [], 0.15
for line in lines:
    extra = 0.6 if line.endswith('||') else 0.0
    line = line.rstrip('|').strip()
    for g in pipe(line, voice=a.voice, speed=a.speed, split_pattern=None):
        au = g.audio.numpy().astype(np.float32)
        cur = None
        for tok in g.tokens:
            txt = tok.text
            if not re.search(r'\w', txt):  # punctuation: glue to previous word
                if cur: cur['word'] += txt; cur['_ws'] = bool(tok.whitespace)
                continue
            s = tok.start_ts if tok.start_ts is not None else (cur['end'] - t if cur else 0)
            e = tok.end_ts if tok.end_ts is not None else s + 0.25
            if cur and not cur.get('_ws', True):  # no whitespace before: merge (e.g. hyphenated pieces)
                cur['word'] += txt; cur['end'] = round(t + e, 3); cur['_ws'] = bool(tok.whitespace); continue
            cur = {'word': txt, 'start': round(t + s, 3), 'end': round(t + e, 3), '_ws': bool(tok.whitespace)}
            words.append(cur)
        audio.append(au); t += len(au) / SR
    pad = a.gap + extra
    audio.append(np.zeros(int(pad * SR), dtype=np.float32)); t += pad
for w in words: w.pop('_ws', None)
y = np.concatenate(audio); y = y / max(1e-6, np.abs(y).max()) * 0.89
v = os.path.join(a.proj, 'voice'); os.makedirs(v, exist_ok=True)
sf.write(os.path.join(v, 'voice.wav'), y, SR)
json.dump({'source': 'kokoro:' + a.voice, 'words': words}, open(os.path.join(v, 'words.json'), 'w'), indent=1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(v, 'voice.wav'), '-ar', '48000', '-ac', '1', os.path.join(v, 'voiceover.wav')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(v, 'voice.wav'), '-b:a', '128k', os.path.join(v, 'voice.mp3')], check=True)
print(f'words={len(words)} duration={len(y)/SR:.2f}s last_word_end={words[-1]["end"]}')

"""Insert dramatic pauses into a project's voice track and shift word timings.
usage: python3 tools/pad_voice.py <project_dir> "<phrase>=<seconds>" ...
Each phrase is matched (case-insensitive, punctuation ignored) against the word list; the pause goes after its last word.
Keeps the untouched originals as voice/voiceover.orig.wav and voice/words.orig.json (re-running starts from them).
"""
import sys, os, json, re, shutil, subprocess
import numpy as np, soundfile as sf
proj = sys.argv[1]; v = os.path.join(proj, 'voice')
for a, b in [('voiceover.wav', 'voiceover.orig.wav'), ('words.json', 'words.orig.json')]:
    if not os.path.exists(os.path.join(v, b)): shutil.copy(os.path.join(v, a), os.path.join(v, b))
y, sr = sf.read(os.path.join(v, 'voiceover.orig.wav'), dtype='float32')
W = json.load(open(os.path.join(v, 'words.orig.json')))
words = W['words']
norm = lambda s: re.sub(r'[^\w]', '', s.lower())
toks = [norm(w['word']) for w in words]
cuts = []
for arg in sys.argv[2:]:
    ph, sec = arg.rsplit('=', 1); target = [norm(x) for x in ph.split() if norm(x)]
    hit = [i for i in range(len(toks) - len(target) + 1) if toks[i:i + len(target)] == target]
    if not hit: sys.exit(f'phrase not found: {ph}')
    k = hit[0] + len(target) - 1
    t = (words[k]['end'] + words[k + 1]['start']) / 2 if k + 1 < len(words) else words[k]['end'] + 0.05
    cuts.append((t, float(sec), k))
cuts.sort()
out, last, shift = [], 0, 0.0
for t, sec, k in cuts:
    i = int(t * sr); out += [y[last:i], np.zeros(int(sec * sr), dtype=np.float32)]; last = i
    for w in words[k + 1:]: w['start'] = round(w['start'] + sec, 3); w['end'] = round(w['end'] + sec, 3)
out.append(y[last:])
y2 = np.concatenate(out)
sf.write(os.path.join(v, 'voiceover.wav'), y2, sr)
json.dump(W, open(os.path.join(v, 'words.json'), 'w'), indent=1)
print(f'inserted {len(cuts)} pauses (+{sum(c[1] for c in cuts):.2f}s) -> {len(y2)/sr:.2f}s, last word ends {words[-1]["end"]}')

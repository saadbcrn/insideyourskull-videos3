# Voice + sound kit (Inside Your Skull)

Why our Kokoro videos sounded expressive: the voice is NOT read in one block.

## Voice rules
1. Write the narration for the ear: 1 sentence per line, short (4-12 words), punctuation forces pauses and rising tone. Questions end with "?". Use "..." sparingly.
2. One line of the text file = one TTS chunk (kokoro_tts.py). Add `||` at the end of a line for a 0.6 s dramatic pause (before a reveal / after the hook / before the punchline).
3. Voice: `af_heart` (Kokoro), speed 1.0 (0.95 for emotional lines), gap 0.22 s between lines. 3.6-3.9 words/s overall.
4. After synthesis, use `pad_voice.py <project> "phrase=0.4" ...` to insert extra pauses after key phrases (words.json timings are shifted automatically). Use it on: the hook's last word, each plant, the final twist.
5. ElevenLabs Brian is the first choice if credits exist; fall back to Kokoro otherwise. Word timestamps (words.json) drive the word-by-word subtitles in both cases.

## Install Kokoro (once)
pip install kokoro soundfile numpy espeakng-loader   (needs ffmpeg). Model downloads from Hugging Face on first run.
Usage: python3 kokoro_tts.py <project_dir> <text_file> --voice af_heart --speed 1.0 --gap 0.22
Outputs: <project>/voice/{voice.wav, voiceover.wav, words.json, voice.mp3}

## Sound design (this is half of the "expressive" feel)
Never ship voice alone. Mix, with ffmpeg or Blender VSE, at -14 LUFS final:
- Ambient bed (city / murmur / roomtone) at about -29 dB, changing with each location.
- Music under the voice, mood per section (playful, wonder, sad, tension, mystery, calm), intensity 0.35-0.6, around -19 dB. Tension before the twist, calm for the explanation, playful at the end.
- SFX locked to cuts and words, -9 to -17 dB: `impact`+`hit` on the hook, `pop` when an object appears, `whoosh`/`swish` on transitions, `ding`+`shimmer` on payoffs, `riser` before a reveal, `heartbeat`/`clock`/`tick` for tension, `glitch` for weird moments, `footstep` when walking. A dense SFX every 0.5-1.5 s.
- See example_sound_plan.py for a real 91 s plan: AMB=[(t0,t1,name,gain)], MUSIC=[{start,end,mood,intensity}], SFX=[(t,name,gain,{extra})]. Generate SFX with ffmpeg synth (sine/noise envelopes) or any free pack.

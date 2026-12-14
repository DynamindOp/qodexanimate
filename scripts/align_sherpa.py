"""Fallback aligner when faster-whisper's model can't be downloaded (offline). Uses a streaming zipformer from sherpa-onnx.
usage: python align_sherpa.py <narration.wav> <script.txt> <words.json> <model_dir>
Same output format as align.py."""
import sys, json, re, subprocess, difflib
import numpy as np, imageio_ffmpeg, sherpa_onnx
wav, script_path, out, md = sys.argv[1:5]
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
rec = sherpa_onnx.OnlineRecognizer.from_transducer(
    tokens=f"{md}/tokens.txt", encoder=f"{md}/encoder-epoch-99-avg-1-chunk-16-left-128.int8.onnx",
    decoder=f"{md}/decoder-epoch-99-avg-1-chunk-16-left-128.onnx", joiner=f"{md}/joiner-epoch-99-avg-1-chunk-16-left-128.int8.onnx",
    num_threads=4, sample_rate=16000, feature_dim=80, decoding_method="greedy_search")
s = rec.create_stream()
step = 16000
for i in range(0, len(audio), step):
    s.accept_waveform(16000, audio[i:i + step])
    while rec.is_ready(s): rec.decode_stream(s)
s.accept_waveform(16000, np.zeros(16000 * 2, dtype=np.float32)); s.input_finished()
while rec.is_ready(s): rec.decode_stream(s)
r = rec.get_result_all(s)
toks, ts = list(r.tokens), list(r.timestamps)
heard = []  # words from BPE tokens: a token starting with "▁" starts a word
for t, tm in zip(toks, ts):
    if t[:1] in ("\u2581", " ") or not heard: heard.append([t.lstrip("\u2581 "), tm, tm])
    else: heard[-1][0] += t; heard[-1][2] = tm
# a word ends 0.08 s after its last token starts, but not after the next word starts
for k, h in enumerate(heard):
    nxt = heard[k + 1][1] if k + 1 < len(heard) else 1e9
    h[2] = min(h[2] + 0.12, nxt)
norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("\u2019", "'"))
script = [w for w in open(script_path, encoding="utf-8").read().split() if norm(w)]
a, b = [norm(w) for w in script], [norm(h[0]) for h in heard]
times = [None] * len(script)
for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
        for k in range(i1 - i0): times[i0 + k] = (heard[j0 + k][1], heard[j0 + k][2])
missing = [i for i, t in enumerate(times) if t is None]
for i in missing:
    p = next((k for k in range(i - 1, -1, -1) if times[k]), None); n = next((k for k in range(i + 1, len(times)) if times[k] and k not in missing), None)
    t0 = times[p][1] if p is not None else 0.0; t1 = times[n][0] if n is not None else len(audio) / 16000
    run = [k for k in missing if (p is None or k > p) and (n is None or k < n)]
    j = run.index(i); st = (t1 - t0) / len(run); times[i] = (t0 + j * st, t0 + (j + 1) * st)
win = 320; n = len(audio) // win
rms = np.sqrt((audio[:n * win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
loud = np.nonzero(20 * np.log10(rms) > -40)[0]
speech_end = float((loud[-1] + 1) * win / 16000) if len(loud) else len(audio) / 16000
json.dump({"speech_end": round(speech_end, 3), "words": [{"w": w, "t": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(script, times)]}, open(out, "w", encoding="utf-8"), indent=1)
print(f"{len(script)} script words, {len(heard)} heard, {len(missing)} interpolated{': ' + ', '.join(script[i] for i in missing) if missing else ''}; speech ends at {speech_end:.2f} s")
print("HEARD:", " ".join(h[0] for h in heard))

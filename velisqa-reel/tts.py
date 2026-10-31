import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
voice = sys.argv[1]; out = sys.argv[2]
lines = [
 ("हर चमक में, छुपी है एक कहानी।", 0.9),
 ("वेलिस्क़ा।", 0.6),
 ("बारीक कारीगरी, बेमिसाल ख़ूबसूरती।", 0.7),
 ("हर गहना, सिर्फ़ आपके लिए।", 0.8),
 ("क्योंकि आप हैं, सबसे ख़ास।", 0.8),
 ("Shop on velisqa dot com.", 0.4),
]
parts=[]; sr=None; times=[]; t=0.0
for i,(txt,pause) in enumerate(lines):
    lang = "en-us" if txt.startswith("Shop") else "hi"
    a, sr = k.create(txt, voice=voice if lang=="hi" else voice, speed=0.88, lang=lang)
    times.append((round(t,2), round(t+len(a)/sr,2), txt)); t += len(a)/sr + pause
    parts += [a, np.zeros(int(pause*sr), dtype=a.dtype)]
sf.write(out, np.concatenate(parts), sr)
for x in times: print(x)
print("total", round(t,2))

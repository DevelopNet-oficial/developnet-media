"""Voz en off de Daniela (es_AR, Piper). La usa voz_rapida.py.

Modelo: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-es_AR-daniela-high.tar.bz2
Descomprimir en $VOZ_MODELS (por defecto /tmp/voz-models). Motor: pip install piper-tts soundfile
"""
import os, io, wave
import numpy as np, soundfile as sf
from piper import PiperVoice, SynthesisConfig

MODELS = os.environ.get('VOZ_MODELS', '/tmp/voz-models')

# Cómo se dicen las palabras que la voz pronuncia mal. "DevelopNet" se dice "Divélop Net" (aprobado por Mateo).
FIX = {'DevelopNet': 'Divélop Net', 'IA': 'i a', 'stock': 'estok', 'online': 'onlain', 'WhatsApp': 'guasap'}


def engine(name='es_AR-daniela-high'):
    v = PiperVoice.load(os.path.join(MODELS, f'vits-piper-{name}', f'{name}.onnx'))
    v.sample_rate = v.config.sample_rate
    return v


def say(tts, txt, speed=1.0):
    for a, b in FIX.items():
        txt = txt.replace(a, b)
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        tts.synthesize_wav(txt, w, syn_config=SynthesisConfig(length_scale=1.0 / speed, noise_scale=0.72, noise_w_scale=0.9))
    buf.seek(0)
    a, sr = sf.read(buf, dtype='float32')
    nz = np.where(np.abs(a) > 0.01)[0]  # recorta silencios de punta
    a = a[max(nz[0] - 100, 0): nz[-1] + 400] if len(nz) else a
    return a, sr

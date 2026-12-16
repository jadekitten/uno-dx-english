"""voicetx.py: transcribe the voice clips (files/*.PCM, AIFF) with the locally cached faster-whisper large-v3
-> build/voice/transcripts.tsv  (file, seconds, japanese)"""
import glob, os, struct, sys
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding="utf-8")
dev = 'cuda' if len(sys.argv) < 2 else sys.argv[1]
m = WhisperModel('large-v3', device=dev, compute_type='float16' if dev == 'cuda' else 'int8')
out = open('build/voice/transcripts.tsv', 'w', encoding='utf-8')
for f in sorted(glob.glob('files/*.PCM')):
    if os.path.basename(f).startswith('SEG'): continue          # Sega jingle, not a voice
    d = open(f, 'rb').read(); n = struct.unpack('>I', d[0x16:0x1a])[0]
    segs, _ = m.transcribe(f, language='ja', beam_size=5, vad_filter=False, condition_on_previous_text=False)
    t = ''.join(s.text for s in segs).strip()
    out.write('%s\t%.2f\t%s\n' % (os.path.basename(f), n/22050, t)); out.flush()
    print(os.path.basename(f), t, flush=True)

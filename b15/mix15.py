import subprocess, re
A='/home/user/india-ai-blender-kit/b15/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block15/block15-voice.mp3'
DUR=33.8; BED0=249.8
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
import os
TEAR='/mnt/project-files/india-ai-video/visuals/blocks-102/block15/sfx-paper-tear.mp3'
TEAR=TEAR if os.path.exists(TEAR) else SX+'paper-flip.mp3'
ev=[(SX+'whoosh-down.mp3',0.2,-19),(SX+'whoosh-down.mp3',3.7,-19),(SX+'slide-in.mp3',8.9,-14),(SX+'whoosh-down.mp3',9.0,-20),
    (SX+'slide-in.mp3',15.85,-13),(SX+'card-taps.mp3',17.0,-19),(SX+'whoosh-down.mp3',19.6,-15),(TEAR,19.88,-10),(SX+'whoosh-down.mp3',20.6,-14),
    (SX+'slide-in.mp3',21.4,-17),(SX+'slide-in.mp3',22.25,-18),(SX+'slide-in.mp3',23.1,-18),
    (SX+'paper-flip.mp3',24.6,-14),(SX+'paper-flip.mp3',25.25,-14),(SX+'paper-flip.mp3',25.9,-13),(SX+'whoosh-down.mp3',27.0,-19),(SX+'whoosh-down.mp3',29.4,-19),
    (SX+'card-taps.mp3',31.0,-14),(SX+'card-taps.mp3',31.6,-14),(SX+'card-taps.mp3',32.2,-14),(SX+'card-taps.mp3',32.8,-13)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix15.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix15.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

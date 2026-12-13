import subprocess, re
A='/home/user/india-ai-blender-kit/b22/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block22/block22-voice.mp3'
DUR=25.0; BED0=454.4
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'slide-in.mp3',0.45,-18),(SX+'whoosh-down.mp3',0.9,-18),(SX+'whoosh-down.mp3',1.9,-19),(SX2+'sfx-thud.mp3',2.95,-17),
    (SX+'ribbon-flap.mp3',4.85,-15),(SX+'tag-flip.mp3',5.3,-17),(SX+'slide-in.mp3',6.95,-16),(SX+'slide-in.mp3',7.15,-17),
    (SX2+'sfx-tick.mp3',11.275,-15),(SX2+'sfx-tick.mp3',12.225,-15),(SX2+'sfx-tick.mp3',13.175,-15),(SX2+'sfx-tick.mp3',14.125,-15),
    (SX+'paper-flip.mp3',15.5,-16),(SX+'whoosh-down.mp3',16.6,-19),(SX+'whoosh-down.mp3',18.4,-19),(SX2+'sfx-paper.mp3',20.95,-15)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix22.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix22.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

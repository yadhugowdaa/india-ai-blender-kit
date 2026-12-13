import subprocess, re
A='/home/user/india-ai-blender-kit/b17/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block17/block17-voice.mp3'
DUR=35.7; BED0=316.6
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.5,-16),(SX+'whoosh-down.mp3',5.6,-19),(SX2+'sfx-thud.mp3',6.85,-13),
    (SX+'whoosh-down.mp3',10.9,-19)]
ev+=[(SX+'paper-flip.mp3',11.3+i*0.28,-17) for i in range(12)]+[(SX2+'sfx-thud.mp3',11.55+i*0.28,-21) for i in range(12)]
ev+=[(SX+'whoosh-down.mp3',15.4,-17),(SX+'whoosh-down.mp3',29.5,-17),(SX+'slide-in.mp3',29.7,-15)]
ev+=[(SX2+'sfx-tick.mp3',15.0+i*0.8+0.34,-19) for i in range(9)]+[(SX+'zero-slam.mp3',22.5,-16)]+[(SX2+'sfx-tick.mp3',30.76+i*0.8,-19) for i in range(6)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix17.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix17.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

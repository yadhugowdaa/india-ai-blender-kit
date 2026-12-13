import subprocess, re
A='/home/user/india-ai-blender-kit/b19/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block19/block19-voice.mp3'
DUR=16.6; BED0=382.2
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.3,-18),(SX+'slide-in.mp3',1.0,-14)]
ev+=[(SX+'slide-in.mp3',3.3+i*0.17,-22) for i in range(17)]
ev+=[(SX+'paper-flip.mp3',5.9,-15),(SX+'whoosh-down.mp3',9.0,-15)]
ev+=[(SX2+'sfx-tick.mp3',10.7+i*0.1,-21) for i in range(20)]+[(SX2+'sfx-thud.mp3',12.65,-15)]
ev+=[(SX+'slide-in.mp3',t,-17) for t in (13.0,13.5,14.0)]+[(SX+'card-taps.mp3',t,-15) for t in (13.55,14.05,14.55)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix19.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix19.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

import subprocess, re
A='/home/user/india-ai-blender-kit/b16/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block16/block16-voice.mp3'
DUR=33.0; BED0=283.6
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[('/mnt/project-files/india-ai-video/visuals/blocks-102/block16/sfx-alarm.mp3',11.0,-15),('/mnt/project-files/india-ai-video/visuals/blocks-102/block16/sfx-alarm.mp3',12.6,-19),(SX+'whoosh-down.mp3',1.0,-20),(SX+'whoosh-down.mp3',10.3,-15),(SX2+'sfx-boom.mp3',10.85,-17),
    (SX+'card-taps.mp3',12.1,-18),(SX+'whoosh-down.mp3',14.3,-19),(SX+'whoosh-down.mp3',20.1,-13),(SX+'whoosh-down.mp3',21.3,-16),
    (SX+'slide-in.mp3',22.3,-17)]
ev+=[(SX2+'sfx-tick.mp3',29.8+i*0.12,-19) for i in range(1,14)]+[(SX2+'sfx-thud.mp3',31.4,-14)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix16.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix16.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

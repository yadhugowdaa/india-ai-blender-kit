import subprocess, re
A='/home/user/b11/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block11/block11-voice.mp3'
DUR=46.6; TRIM=0.0; BED0=91.2
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.0,-12),(SX+'zero-slam.mp3',11.1,-10),(SX+'slide-in.mp3',13.2,-15),(SX+'slide-in.mp3',17.2,-15),
    (SX+'whoosh-down.mp3',18.4,-12),(SX2+'sfx-paper.mp3',18.5,-13),(SX2+'sfx-thud.mp3',20.4,-14),(SX2+'sfx-thud.mp3',20.8,-11),
    (SX+'marker-line.mp3',21.3,-14),(SX2+'sfx-thud.mp3',22.32,-11),(SX2+'sfx-thud.mp3',24.12,-11),(SX2+'sfx-thud.mp3',26.56,-11),
    (SX+'whoosh-down.mp3',28.75,-13),(SX2+'sfx-thud.mp3',29.0,-10),(SX+'portal-hit.mp3',31.0,-17),(SX+'slide-in.mp3',34.9,-16),
    (SX2+'sfx-paper.mp3',35.4,-13),(SX+'whoosh-down.mp3',36.75,-12),(SX+'whoosh-down.mp3',39.45,-13),(SX+'card-taps.mp3',40.0,-12),
    (SX+'slide-in.mp3',41.05,-12),(SX+'zero-slam.mp3',41.76,-10),(SX+'portal-hit.mp3',42.75,-15)]
ev+=[(SX2+'sfx-tick.mp3',0.6+i*0.055,-19) for i in range(22)]+[(SX2+'sfx-tick.mp3',4.75+i*0.06,-19) for i in range(14)]
ev+=[(SX2+'sfx-tick.mp3',6.25+0.42*j+i*0.05,-19) for j in range(6) for i in range(7)]+[(SX2+'sfx-tick.mp3',6.85+i*0.05,-19) for i in range(7)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=[f'[0:a]atrim={TRIM},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',
    f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix11.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix11.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

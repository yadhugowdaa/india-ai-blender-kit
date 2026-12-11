import subprocess, re
A='/home/user/b13/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block13/block13-voice.mp3'
DUR=32.6; TRIM=0.0; BED0=177.8
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.35,-15),(SX+'whoosh-down.mp3',1.45,-13),(SX+'portal-hit.mp3',2.3,-15),(SX2+'sfx-thud.mp3',4.3,-14),
    (SX+'whoosh-down.mp3',7.3,-13),(SX+'portal-hit.mp3',7.95,-16),(SX+'whoosh-down.mp3',8.55,-15),(SX2+'sfx-boom.mp3',10.45,-18),(SX+'whoosh-down.mp3',11.1,-12),(SX+'portal-hit.mp3',11.45,-14),
    (SX2+'sfx-thud.mp3',12.4,-14),(SX+'paper-flip.mp3',13.4,-14),(SX+'slide-in.mp3',14.0,-15),(SX+'whoosh-down.mp3',17.3,-14),(SX+'card-taps.mp3',18.2,-15),(SX+'card-taps.mp3',19.1,-15),
    (SX+'whoosh-down.mp3',20.4,-14),(SX+'paper-flip.mp3',21.6,-15),(SX+'card-taps.mp3',23.8,-14),(SX+'slide-in.mp3',25.45,-15),(SX+'marker-line.mp3',27.95,-15),(SX2+'sfx-thud.mp3',29.64,-11),(SX+'zero-slam.mp3',30.88,-10)]
ev+=[(SX2+'sfx-tick.mp3',9.95+i*0.03,-20) for i in range(14)]+[(SX2+'sfx-tick.mp3',11.5+i*0.07,-19) for i in range(14)]+[(SX2+'sfx-tick.mp3',25.6+i*0.2,-18) for i in range(20)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=[f'[0:a]atrim={TRIM},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',
    f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix13.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix13.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

import subprocess, re
A='/home/user/b12/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block12/block12-voice.mp3'
DUR=40.0; TRIM=0.0; BED0=137.8
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.0,-15),(SX+'portal-hit.mp3',2.05,-16),(SX2+'sfx-paper.mp3',4.0,-14),(SX+'paper-flip.mp3',4.4,-14),(SX2+'sfx-paper.mp3',5.0,-15),(SX+'paper-flip.mp3',5.6,-15),
    (SX+'whoosh-down.mp3',6.6,-13),(SX+'card-taps.mp3',8.0,-17),(SX+'card-taps.mp3',9.1,-17),(SX+'card-taps.mp3',10.0,-17),(SX+'slide-in.mp3',10.6,-15),(SX+'zero-slam.mp3',13.76,-12),
    (SX+'whoosh-down.mp3',16.6,-13),(SX+'marker-line.mp3',18.05,-14),(SX+'slide-in.mp3',19.2,-15),(SX+'whoosh-down.mp3',21.85,-14),(SX+'portal-hit.mp3',25.2,-16),(SX+'card-taps.mp3',25.5,-14),
    (SX+'whoosh-down.mp3',27.0,-13),(SX+'whoosh-down.mp3',33.2,-13),(SX2+'sfx-thud.mp3',36.0,-9),(SX2+'sfx-boom.mp3',36.0,-16),(SX+'zero-slam.mp3',38.08,-10)]
ev+=[(SX2+'sfx-tick.mp3',6.95+i*0.035,-19) for i in range(18)]+[(SX2+'sfx-tick.mp3',31.36+i*0.09,-16) for i in range(10)]
ev+=[(SX2+'sfx-thud.mp3',33.63+i*0.16,-18) for i in range(11)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=[f'[0:a]atrim={TRIM},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',
    f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix12.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix12.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

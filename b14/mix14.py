import subprocess, re
A='/home/user/india-ai-blender-kit/b14/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block14/block14-voice.mp3'
DUR=39.4; BED0=210.4
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.1,-16),(SX+'portal-hit.mp3',1.95,-17),(SX+'whoosh-down.mp3',3.4,-16),(SX2+'sfx-thud.mp3',4.55,-16),
    (SX+'whoosh-down.mp3',6.8,-13),(SX+'whoosh-down.mp3',8.45,-14),(SX+'whoosh-down.mp3',9.05,-15),(SX2+'sfx-thud.mp3',9.45,-13),
    (SX+'tag-flip.mp3',14.0,-14),(SX+'tag-flip.mp3',14.6,-14),(SX+'tag-flip.mp3',15.05,-13),
    (SX+'whoosh-down.mp3',17.25,-14),(SX+'card-taps.mp3',18.5,-17),(SX+'portal-hit.mp3',22.7,-15),
    (SX+'slide-in.mp3',25.15,-14),(SX+'whoosh-down.mp3',30.3,-18),(SX+'whoosh-down.mp3',33.8,-18),(SX+'whoosh-down.mp3',35.3,-17),(SX2+'sfx-thud.mp3',37.8,-11)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix14.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix14.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

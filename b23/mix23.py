import subprocess, re
A='/home/user/india-ai-blender-kit/b23/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block23/block23-voice.mp3'
DUR=34.0; BED0=479.4
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'slide-in.mp3',0.55,-17),(SX+'paper-flip.mp3',2.8,-17),(SX+'marker-line.mp3',5.0,-13),(SX+'marker-line.mp3',6.35,-14),
    (SX+'slide-in.mp3',9.2,-16),(SX+'marker-line.mp3',10.05,-13),(SX2+'sfx-thud.mp3',12.55,-12),(SX+'paper-flip.mp3',15.3,-15),
    (SX+'card-taps.mp3',19.75,-17),(SX+'card-taps.mp3',20.25,-17),(SX+'card-taps.mp3',20.75,-17),(SX+'card-taps.mp3',21.25,-17),
    (SX+'tag-flip.mp3',21.6,-17),(SX+'whoosh-down.mp3',25.7,-18),(SX+'slide-in.mp3',26.0,-17),(SX2+'sfx-thud.mp3',28.15,-15),
    (SX+'tag-flip.mp3',28.2,-17),(SX+'tag-flip.mp3',29.15,-16)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix23.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix23.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

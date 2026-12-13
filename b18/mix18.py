import subprocess, re
A='/home/user/india-ai-blender-kit/b18/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block18/block18-voice.mp3'
DUR=29.9; BED0=352.3
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',1.0,-18),(SX+'card-taps.mp3',4.55,-16),(SX+'card-taps.mp3',5.05,-16),
    (SX+'whoosh-down.mp3',7.2,-18),(SX+'slide-in.mp3',8.0,-17),(SX+'slide-in.mp3',8.4,-14),(SX2+'sfx-thud.mp3',10.25,-17),
    (SX+'whoosh-down.mp3',11.7,-18),(SX+'whoosh-down.mp3',15.9,-18),(SX+'paper-flip.mp3',16.4,-16),
    (SX+'marker-line.mp3',25.4,-12),(SX+'marker-line.mp3',27.0,-12)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix18.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix18.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

import subprocess, re
A='/home/user/india-ai-blender-kit/b27/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block27/block27-voice.mp3'
DUR=38.6; BED0=606.3
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.6,-20),(SX+'paper-flip.mp3',2.0,-18),(SX+'paper-flip.mp3',2.25,-18),(SX+'paper-flip.mp3',2.5,-18),(SX+'paper-flip.mp3',2.75,-18),(SX+'slide-in.mp3',3.2,-17),(SX2+'sfx-tick.mp3',13.6,-14),(SX2+'sfx-tick.mp3',14.0,-14),(SX2+'sfx-thud.mp3',14.6,-12),(SX+'whoosh-down.mp3',15.6,-20),(SX2+'sfx-tick.mp3',19.6,-17),(SX2+'sfx-tick.mp3',20.3,-17),(SX+'tag-flip.mp3',21.0,-17),(SX+'whoosh-down.mp3',22.6,-20),(SX+'tag-flip.mp3',28.9,-16),(SX+'whoosh-down.mp3',30.3,-20),(SX+'card-taps.mp3',30.9,-16),(SX+'marker-line.mp3',35.3,-15)]
inp=['-ss','0.70','-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix27.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix27.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

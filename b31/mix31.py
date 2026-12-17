import subprocess, re
A='/home/user/india-ai-blender-kit/b31/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block31/block31-voice.mp3'
DUR=24.72; BED0=742.28
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.4,-19),(SX+'tag-flip.mp3',1.0,-16),(SX+'card-taps.mp3',6.0,-15),(SX+'marker-line.mp3',12.7,-14),(SX+'whoosh-down.mp3',13.4,-21),(SX+'slide-in.mp3',13.5,-18),(SX2+'sfx-tick.mp3',14.0,-15),(SX+'whoosh-down.mp3',16.9,-21),(SX+'card-taps.mp3',17.7,-15),(SX+'card-taps.mp3',20.0,-15),(SX+'card-taps.mp3',20.6,-15),(SX+'marker-line.mp3',21.4,-14)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix31.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix31.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

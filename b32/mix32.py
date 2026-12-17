import subprocess, re
A='/home/user/india-ai-blender-kit/b32/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block32/block32-voice.mp3'
DUR=41.04; BED0=767.0
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.9,-20),(SX+'slide-in.mp3',6.2,-19),(SX+'whoosh-down.mp3',6.8,-22),(SX+'zero-slam.mp3',10.45,-17),(SX+'card-taps.mp3',14.1,-16),(SX+'card-taps.mp3',14.3,-17),(SX+'card-taps.mp3',15.0,-17),(SX+'card-taps.mp3',15.9,-17),(SX+'card-taps.mp3',17.9,-15),(SX+'card-taps.mp3',21.9,-15),(SX+'marker-line.mp3',26.9,-14),(SX+'slide-in.mp3',29.5,-19),(SX+'whoosh-down.mp3',30.3,-22),(SX2+'sfx-tick.mp3',31.3,-15),(SX+'whoosh-down.mp3',36.3,-20),(SX+'slide-in.mp3',36.9,-14),(SX2+'sfx-tick.mp3',38.45,-14)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix32.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix32.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

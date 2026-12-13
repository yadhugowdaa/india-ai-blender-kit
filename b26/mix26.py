import subprocess, re
A='/home/user/india-ai-blender-kit/b26/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block26/block26-voice.mp3'
DUR=26.9; BED0=579.4
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'slide-in.mp3',0.4,-17),(SX2+'sfx-thud.mp3',1.9,-17),(SX+'whoosh-down.mp3',6.4,-20),(SX+'card-taps.mp3',8.0,-17),(SX2+'sfx-tick.mp3',14.300,-22),(SX2+'sfx-tick.mp3',14.525,-22),(SX2+'sfx-tick.mp3',14.750,-22),(SX2+'sfx-tick.mp3',14.975,-22),(SX2+'sfx-tick.mp3',15.200,-22),(SX2+'sfx-tick.mp3',15.425,-22),(SX2+'sfx-tick.mp3',15.650,-22),(SX2+'sfx-tick.mp3',15.875,-22),(SX2+'sfx-tick.mp3',16.100,-22),(SX2+'sfx-tick.mp3',16.325,-22),(SX2+'sfx-tick.mp3',16.550,-22),(SX2+'sfx-tick.mp3',16.775,-22),(SX+'whoosh-down.mp3',17.9,-20),(SX+'tag-flip.mp3',19.0,-17),(SX+'whoosh-down.mp3',23.6,-20),(SX2+'sfx-thud.mp3',24.6,-14)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix26.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix26.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

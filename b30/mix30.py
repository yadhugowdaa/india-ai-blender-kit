import subprocess, re
A='/home/user/india-ai-blender-kit/b30/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block30/block30-voice.mp3'
DUR=30.72; BED0=711.56
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.5,-21),(SX+'card-taps.mp3',1.6,-16),(SX+'card-taps.mp3',4.3,-16),(SX+'card-taps.mp3',9.3,-16),(SX+'whoosh-down.mp3',10.4,-19),(SX2+'sfx-thud.mp3',11.9,-18),(SX2+'sfx-thud.mp3',12.5,-18),(SX2+'sfx-thud.mp3',13.1,-18),(SX+'whoosh-down.mp3',13.8,-21),(SX+'slide-in.mp3',14.0,-18),(SX+'tag-flip.mp3',14.6,-15),(SX+'slide-in.mp3',17.2,-17),(SX2+'sfx-thud.mp3',17.55,-14),(SX+'paper-flip.mp3',21.7,-15),(SX+'marker-line.mp3',24.6,-14),(SX+'whoosh-down.mp3',26.7,-20),(SX+'slide-in.mp3',27.0,-18),(SX2+'sfx-thud.mp3',28.2,-13)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix30.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix30.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

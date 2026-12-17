import subprocess, re
A='/home/user/india-ai-blender-kit/b29/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block29/block29-voice.mp3'
DUR=32.96; BED0=678.6
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.6,-20),(SX+'slide-in.mp3',1.2,-18),(SX+'slide-in.mp3',1.6,-18),(SX+'slide-in.mp3',2.0,-18),(SX2+'sfx-tick.mp3',5.9,-15),(SX+'paper-flip.mp3',7.5,-17),(SX+'slide-in.mp3',9.8,-17),(SX2+'sfx-thud.mp3',10.95,-15),(SX+'slide-in.mp3',10.7,-17),(SX2+'sfx-thud.mp3',11.85,-15),(SX+'slide-in.mp3',11.6,-17),(SX2+'sfx-thud.mp3',12.75,-15),(SX+'whoosh-down.mp3',13.1,-21),(SX+'tag-flip.mp3',13.2,-16),(SX+'tag-flip.mp3',14.5,-15),(SX+'tag-flip.mp3',14.8,-16),(SX+'whoosh-down.mp3',16.9,-21),(SX+'slide-in.mp3',17.0,-18),(SX+'whoosh-down.mp3',22.1,-20),(SX+'card-taps.mp3',22.6,-16),(SX+'card-taps.mp3',28.3,-16),(SX2+'sfx-thud.mp3',30.6,-11)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix29.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix29.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

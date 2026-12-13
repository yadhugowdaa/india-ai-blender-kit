import subprocess, re
A='/home/user/india-ai-blender-kit/b21/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block21/block21-voice.mp3'
DUR=24.4; BED0=430.0
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.4,-15),(SX+'paper-flip.mp3',17.7,-14),(SX+'slide-in.mp3',19.0,-14),(SX+'slide-in.mp3',23.6,-15)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
CLIP='/home/user/india-ai-blender-kit/b21/clipN.wav'
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
inp+=['-i',CLIP]; ci=len(ev)+2
fc.append(f'[{ci}:a]atrim=0:6.2,afade=t=in:st=0:d=0.4,afade=t=out:st=5.0:d=1.2,volume=-15dB,adelay=300|300[clip]'); labs.append('[clip]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix21.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix21.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

import subprocess, re
A='/home/user/india-ai-blender-kit/b34/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block34/block34-voice.mp3'
DUR=25.36; BED0=825.24
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'whoosh-down.mp3',0.3,-21),(SX+'card-taps.mp3',4.85,-15),(SX+'marker-line.mp3',6.7,-14),(SX+'paper-flip.mp3',8.6,-18),(SX+'paper-flip.mp3',9.4,-18),(SX+'paper-flip.mp3',10.2,-18),(SX2+'sfx-tick.mp3',10.2,-16),(SX+'card-taps.mp3',13.6,-16),(SX+'card-taps.mp3',14.9,-16),(SX+'slide-in.mp3',16.3,-18),(SX+'slide-in.mp3',17.1,-18),(SX+'whoosh-down.mp3',18.6,-21),(SX+'whoosh-down.mp3',23.2,-19)]
CL='/mnt/project-files/india-ai-video/clips/altman-hopeless-et-conversations.mp4'
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3','-ss','40','-t','8','-i',CL]
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
fc.append('[2:a]loudnorm=I=-16:TP=-1.5,volume=-14dB,afade=t=out:st=7.2:d=0.8[cl]')
labs=['[v]','[bed]','[cl]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+3}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84,afade=t=out:st=25.2:d=0.16[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix34.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix34.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

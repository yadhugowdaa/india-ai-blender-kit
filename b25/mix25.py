import subprocess, re
A='/home/user/india-ai-blender-kit/b25/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block25/block25-voice.mp3'
DUR=29.4; BED0=550.0
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'paper-flip.mp3',0.55,-17),(SX+'paper-flip.mp3',1.3,-18),(SX+'paper-flip.mp3',2.0,-18),(SX+'slide-in.mp3',4.5,-18),(SX+'card-taps.mp3',8.3,-15),(SX+'tag-flip.mp3',14.9,-18),(SX+'paper-flip.mp3',15.300,-21),(SX2+'sfx-tick.mp3',15.350,-20),(SX+'paper-flip.mp3',15.575,-21),(SX2+'sfx-tick.mp3',15.625,-20),(SX+'paper-flip.mp3',15.850,-21),(SX2+'sfx-tick.mp3',15.900,-20),(SX+'paper-flip.mp3',16.125,-21),(SX2+'sfx-tick.mp3',16.175,-20),(SX+'paper-flip.mp3',16.400,-21),(SX2+'sfx-tick.mp3',16.450,-20),(SX+'paper-flip.mp3',16.675,-21),(SX2+'sfx-tick.mp3',16.725,-20),(SX+'paper-flip.mp3',16.950,-21),(SX2+'sfx-tick.mp3',17.000,-20),(SX+'paper-flip.mp3',17.225,-21),(SX2+'sfx-tick.mp3',17.275,-20),(SX+'paper-flip.mp3',17.500,-21),(SX2+'sfx-tick.mp3',17.550,-20),(SX+'paper-flip.mp3',17.775,-21),(SX2+'sfx-tick.mp3',17.825,-20),(SX+'paper-flip.mp3',18.050,-21),(SX2+'sfx-tick.mp3',18.100,-20),(SX+'paper-flip.mp3',18.325,-21),(SX2+'sfx-tick.mp3',18.375,-20),(SX+'paper-flip.mp3',18.600,-21),(SX2+'sfx-tick.mp3',18.650,-20),(SX+'whoosh-down.mp3',20.6,-19),(SX+'tag-flip.mp3',21.4,-17),(SX+'slide-in.mp3',25.6,-15),(SX2+'sfx-thud.mp3',27.3,-13)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix25.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix25.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

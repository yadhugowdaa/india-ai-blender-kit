import subprocess, re
A='/home/user/india-ai-blender-kit/b24/audio/'; SX='/mnt/project-files/india-ai-video/visuals/block-v3/sfx/'; SX2='/mnt/project-files/india-ai-video/visuals/audio/'
V='/mnt/project-files/india-ai-video/visuals/blocks-102/block24/block24-voice.mp3'
DUR=36.6; BED0=513.4
def peak(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.search(r'max_volume: ([-\d.]+)',o).group(1))
ev=[(SX+'slide-in.mp3',0.9,-18),(SX+'tag-flip.mp3',2.55,-17),(SX+'card-taps.mp3',3.43,-19),(SX+'card-taps.mp3',4.33,-19),(SX+'card-taps.mp3',5.13,-19),(SX+'card-taps.mp3',6.03,-19),(SX+'card-taps.mp3',6.93,-19),(SX+'card-taps.mp3',7.83,-19),(SX+'card-taps.mp3',8.73,-19),(SX+'card-taps.mp3',9.63,-19),(SX+'card-taps.mp3',10.53,-19),(SX+'tag-flip.mp3',10.5,-18),(SX+'card-taps.mp3',11.42,-16),(SX+'whoosh-down.mp3',11.6,-14),(SX2+'sfx-thud.mp3',12.75,-18),(SX+'whoosh-down.mp3',15.6,-21),(SX+'whoosh-down.mp3',19.1,-20),(SX+'whoosh-down.mp3',28.8,-20),(SX+'paper-flip.mp3',33.30,-21),(SX+'paper-flip.mp3',33.74,-21),(SX+'paper-flip.mp3',34.19,-21),(SX+'paper-flip.mp3',34.63,-21),(SX+'paper-flip.mp3',35.08,-21)]
inp=['-i',V,'-stream_loop','-1','-i',SX+'bed-pad.mp3']
fc=['[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[v]',f'[1:a]atrim={BED0}:{BED0+DUR},asetpts=PTS-STARTPTS,volume=5dB[bed]']
labs=['[v]','[bed]']
for i,(f,t,g) in enumerate(ev):
    inp+=['-i',f]; gg=-6-peak(f)+g
    fc.append(f'[{i+2}:a]volume={gg:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'); labs.append(f'[s{i}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{DUR},volume=-1.6dB,alimiter=limit=0.84[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','2',A+'mix24.wav'],check=True)
o=subprocess.run(['ffmpeg','-i',A+'mix24.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS',o)[-1])

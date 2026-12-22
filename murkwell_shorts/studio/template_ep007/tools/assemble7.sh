#!/usr/bin/env bash
# assemble7.sh TAG : join segments (each later segment drops the overlap frame), captions + master audio -> out/final_TAG.mp4, out/clean_TAG.mp4
cd __DIR__; T=$1; python3 - "$T" <<'P'
import subprocess, sys, math
T=sys.argv[1]; S=[0,6.023,15.531,23.558,35.311,46.362,58.055,68.953]; E=S[1:]+[74.703]; n=0; fs=[]; fc=[]
for i,(a,b) in enumerate(zip(S,E)):
    f0=math.floor(a*30+1e-6); f1=math.ceil(b*30); skip=max(0,n-f0); n=f1; fs+=['-i',f'render/{T}_{a:g}.mp4']; fc.append(f'[{i}:v]trim=start_frame={skip},setpts=PTS-STARTPTS[v{i}]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*fs,'-filter_complex',';'.join(fc)+';'+''.join(f'[v{i}]' for i in range(len(S)))+f'concat=n={len(S)}:v=1[v]','-map','[v]','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'out/video_{T}.mp4'],check=True); print('frames expected',n)
P
M="-map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest"
ffmpeg -y -loglevel error -i out/video_$T.mp4 -i out/mix_n.wav -vf ass=out/cap.ass $M out/final_$T.mp4 & ffmpeg -y -loglevel error -i out/video_$T.mp4 -i out/mix_n.wav $M out/clean_$T.mp4 & wait
ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration -of csv=p=0 out/final_$T.mp4

cd /tmp/hy; for i in 0 1 2 3 4 5 6 7; do echo $i; done | xargs -P4 -I{} python3 edit4.py seg {} 8
for i in 0 1 2 3 4 5 6 7; do echo "file /tmp/hy/seg_$i.mp4"; done > segs.txt; ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy vid.mp4
ffmpeg -v error -y -i vid.mp4 -i gm.wav -c:v copy -c:a aac -b:a 256k -shortest cut_clean.mp4; ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 cut_clean.mp4

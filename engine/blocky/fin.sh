set -e; cd /tmp/gb; O=/tmp/gb/out; mkdir -p $O
ls fin/*.jpg | wc -l
[ -f ti.mp4 ] || ffmpeg -y -loglevel error -i src.mp4 -vf "select='gte(n,2210)',setpts=N/30/TB" -r 30 -c:v libx264 -crf 14 -pix_fmt yuv420p ti.mp4
V="[0:v]trim=end_frame=2210,setpts=N/30/TB,format=yuv420p[a];[1:v]setpts=N/30/TB,format=yuv420p[b];[a][b]concat=n=2:v=1[v]"
ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i fin/%05d.jpg -i ti.mp4 -i /tmp/hy/gm.wav -filter_complex "$V" -map "[v]" -map 2:a -r 30 -c:v libx264 -preset faster -crf 21 -maxrate 11M -bufsize 22M -c:a aac -b:a 256k -movflags +faststart $O/gravemark_ep01_blocky_clean.mp4 &
ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i fin/%05d.jpg -i ti.mp4 -i /tmp/hy/gm.wav -filter_complex "${V%\[v\]}[c];[c]ass=cap.ass[v]" -map "[v]" -map 2:a -r 30 -c:v libx264 -preset faster -crf 21 -maxrate 11M -bufsize 22M -c:a aac -b:a 256k -movflags +faststart $O/gravemark_ep01_blocky.mp4 &
wait; ls -la $O

cd /tmp/hy; ffmpeg -v error -y -i vid.mp4 -i gm.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart cut_clean.mp4
ffmpeg -v error -y -i vid.mp4 -i gm.wav -vf ass=cap4.ass -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart cut_cap.mp4
rm -f rv/t_*; ffmpeg -v error -y -i cut_cap.mp4 -vf "fps=2,scale=300:-1,tile=8x5" rv/t_%d.jpg

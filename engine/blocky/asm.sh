set -e; cd /tmp/gb
S=${1:-/mnt/project-files/hollow-mark/ep01/final_painted_v3}
# picture 0..2209 from the engine, title from the painted cut's source
ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i fin/%05d.jpg -frames:v 2210 -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 a.mp4
ffmpeg -y -loglevel error -i src.mp4 -vf "select='gte(n,2210)',setpts=N/30/TB" -r 30 -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p ti.mp4

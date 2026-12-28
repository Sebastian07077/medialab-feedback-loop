# Gravemark Episode 01, painted cut

The scripts that turned the painted clips into the finished episode. They run from `/tmp/hy` and read the clips from the project folder `ep01/night/`.

1. `build4.py`: shot list and voice slices, writes the timeline.
2. `darfix.py`: cleans one clip.
3. `edit4.py`: picture edit, camera, grade, impacts, screen lettering. `go.sh` renders it in eight parts.
4. `a4/mix4.py`, `a4/score2.py`: sound mix and score, -14 LUFS.
5. `caps.py`: captions from the voice timings. `fin.sh` joins picture, sound and captions.
6. `cover.py`: cover image.

`rem5.js` is the engine fight, `rem5g.js` the same fight as a motion guide.

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

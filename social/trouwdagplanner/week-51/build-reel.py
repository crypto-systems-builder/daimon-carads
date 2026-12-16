#!/usr/bin/env python3
"""Builds the week 51 Reel (P1, trouwjurk en trouwpak): 1080x1920, 30 fps, 48 kHz audio.
Usage: python3 build-reel.py <clips_dir> <overlays_dir> <music.mp3> <out.mp4>
Clips: Pexels videos 34506424, 36189547, 857189, 5906452 (free Pexels licence, no people), downloaded as <id>.mp4.
Music: Mixkit track 672 (Mixkit Stock Music Free License). Overlays: node build-reel-overlays.js <overlays_dir>."""
import subprocess, sys, os, tempfile
clips, ov, music, out = sys.argv[1:5]
W, H, VH, FPS = 1080, 1920, 1020, 30
# (clip id, start s, end s, slow factor, crop x-centre as share of width)
SEGS = [
    [('34506424', 1.0, 5.0, 1.0, 0.52)],
    [('36189547', 0.5, 5.0, 1.0, 0.495)],
    [('857189', 3.5, 5.55, 1.5, 0.5), ('857189', 5.65, 7.4, 1.2, 0.5)],
    [('5906452', 3.0, 5.9, 1.4, 0.43)],
    [('857189', 11.1, 12.55, 1.5, 0.0), ('857189', 12.65, 13.7, 1.6, 0.5)],
    [('34506424', 6.0, 10.5, 1.0, 0.52)],
]
tmp = tempfile.mkdtemp()
def run(a):
    subprocess.run(a, check=True)
parts = []
for i, shots in enumerate(SEGS, 1):
    subs = []
    for j, (cid, a, b, slow, cx) in enumerate(shots):
        f = f'{tmp}/s{i}_{j}.mp4'
        # crop to the 1080:1020 window around cx, slow down, scale
        vf = (f"crop='min(iw,ih*{W}/{VH})':ih:'max(0,min(iw-ih*{W}/{VH},iw*{cx}-ih*{W}/{VH}/2))':0,"
              f"setpts={slow}*(PTS-STARTPTS),fps={FPS},scale={W}:{VH}:flags=lanczos,eq=saturation=0.92,format=yuv420p")
        run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', f'{clips}/{cid}.mp4',
             '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f])
        subs.append(f)
    lst = f'{tmp}/l{i}.txt'
    open(lst, 'w').write(''.join(f"file '{s}'\n" for s in subs))
    seg = f'{tmp}/seg{i}.mp4'
    dur = sum((b - a) * slow for (_, a, b, slow, _) in shots)
    fc = (f"[0:v]pad={W}:{H}:0:0:color=0x2f5733[v];[v][1:v]overlay=0:0[b];"
          f"[2:v]format=rgba{'' if i == 1 else ',fade=t=in:st=0.15:d=0.45:alpha=1'}[t];[b][t]overlay=0:0,format=yuv420p[o]")
    # the first frame is the cover, so the hook text is there from frame 0
    # the looped stills never end, so the length is set with -t
    run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-loop', '1', '-framerate', str(FPS), '-i', f'{ov}/base.png',
         '-loop', '1', '-framerate', str(FPS), '-i', f'{ov}/text{i}.png', '-filter_complex', fc, '-map', '[o]', '-t', f'{dur:.3f}', '-r', str(FPS),
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', seg])
    parts.append(seg)
lst = f'{tmp}/all.txt'
open(lst, 'w').write(''.join(f"file '{s}'\n" for s in parts))
silent = f'{tmp}/silent.mp4'
run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent])
L = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', silent]).decode())
af = f"atrim=0:{L},afade=t=in:d=1.2,afade=t=out:st={L-2.2:.3f}:d=2.2,loudnorm=I=-20:TP=-3,aresample=48000"
run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', silent, '-ss', '1.3', '-i', music, '-filter_complex',
     f"[0:v]fade=t=out:st={L-0.4:.3f}:d=0.4[v];[1:a]{af}[a]", '-map', '[v]', '-map', '[a]', '-t', f'{L:.3f}',
     '-c:v', 'libx264', '-profile:v', 'high', '-crf', '19', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out])
print('built', out, f'{L:.2f}s')

"""Warm film grade + bloom. python grade.py in.png out.png"""
import subprocess, sys
F = "format=gbrp,split[a][b];[b]curves=all='0/0 0.55/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen,eq=contrast=1.05:saturation=1.12,colorbalance=rs=-.02:bs=.05:rh=.05:bh=-.04,unsharp=5:5:0.6,vignette=PI/6"
if __name__ == '__main__': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-vf', F, sys.argv[2]], check=True)

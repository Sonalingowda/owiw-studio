import glob, subprocess, sys
from PIL import Image, ImageDraw
from make import caption_font
import grade
ref = Image.open('/mnt/user-data/attachments/9683f2b0-39eb-51fe-8d51-2a2735a78719/b382f1bb-image.png').convert('RGB')
crops = [(1029, 2, 1534, 508), (2, 516, 509, 1022), (516, 516, 1021, 1022)]
files = sorted(glob.glob('work/erases_part1/look/*.png'))
sheet = Image.new('RGB', (1500 + 24, 500 + 640 + 130), (18, 18, 24)); d = ImageDraw.Draw(sheet)
d.text((12, 30), 'YOUR REFERENCE', font=caption_font(28), anchor='lm', fill=(236, 245, 40))
d.text((12, 590), 'CURRENT RENDER', font=caption_font(28), anchor='lm', fill=(236, 245, 40))
for i in range(3):
    sheet.paste(ref.crop(crops[i]).resize((500, 500)), (i * 512, 60))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', files[i], '-vf', grade.F, 'reports/_g.png'], check=True)
    sheet.paste(Image.open('reports/_g.png').convert('RGB').resize((360, 640)), (i * 512 + 70, 620))
sheet.save('/home/claude/OWIW_compare_panels_3_to_5.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', files[3], '-vf', grade.F, 'reports/hands.png'], check=True)

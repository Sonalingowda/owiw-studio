from PIL import Image, ImageDraw
from make import caption_font
W, H = 540, 760
out = Image.new('RGB', (W * 2 + 12, H * 2 + 90), (18, 18, 24)); d = ImageDraw.Draw(out)
d.text((out.width / 2, 45), 'OWIW STUDIO  |  Look board for Sonali N Gowda', font=caption_font(34), anchor='mm', fill='white')
for i, label in enumerate(('1. CHARACTERS', '2. THE TOWN', '3. NEW YEAR CLOCK', '4. THE WAVE')):
    x, y = (i % 2) * (W + 12), 90 + (i // 2) * H
    out.paste(Image.open(f'reports/panel{i+1}.png').convert('RGB'), (x, y))
    d.text((x + 18, y + 30), label, font=caption_font(30), anchor='lm', fill=(236, 245, 40), stroke_width=4, stroke_fill='black')
out.save('/home/claude/OWIW_look_board.png')

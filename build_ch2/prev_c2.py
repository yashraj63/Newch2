import sys; sys.path.insert(0,'/home/claude/build_c2')
import ov_c2
from PIL import Image
A=ov_c2.load(); ts=[float(x) for x in sys.argv[1:]]
bg=Image.new('RGB',(1920,1080),(16,26,48))
sh=Image.new('RGB',(960*2,540*((len(ts)+1)//2)))
for i,t in enumerate(ts):
    f=bg.copy().convert('RGBA'); f.alpha_composite(ov_c2.render(t,A)); sh.paste(f.convert('RGB').resize((960,540)),((i%2)*960,(i//2)*540))
sh.save('/home/claude/work/outc2/prev2.jpg',quality=82)

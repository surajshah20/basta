import sys
from PIL import Image
p,cols,w,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
N=['0','1a','1b','2','3','4','5a','5b','6a','6b','6c'];I=[Image.open(f'{p}{n}.png') for n in N];h=int(w*I[0].height/I[0].width);r=-(-len(N)//cols)
o=Image.new('RGB',(cols*(w+3),r*(h+3)))
for i,m in enumerate(I):o.paste(m.convert('RGB').resize((w,h)),(i%cols*(w+3),i//cols*(h+3)))
o.save(out)

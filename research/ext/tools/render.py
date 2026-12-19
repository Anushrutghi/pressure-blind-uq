import fitz,sys; from PIL import Image
d=fitz.open(sys.argv[1]); a,b=int(sys.argv[3]),int(sys.argv[4]); P=[]
for p in list(d)[a:b]: x=p.get_pixmap(dpi=int(sys.argv[5])); P.append(Image.frombytes("RGB",(x.width,x.height),x.samples))
w,h=P[0].size; c=4; r=-(-len(P)//c); o=Image.new("RGB",(w*c,h*r),"white")
for i,p in enumerate(P): o.paste(p,(w*(i%c),h*(i//c)))
o.save(sys.argv[2]); print(len(d),o.size)

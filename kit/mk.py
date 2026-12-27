"""Builds basta-kit from walk.cjs screenshots. Order: vite build, node walk.cjs (desktop/phone), node kit/hero.cjs, python3 kit/mk.py"""
import json,os,shutil,glob,sys
from PIL import Image
S=sys.argv[1]; K=os.path.abspath(sys.argv[2]); W=K+'/public/work/basta/'
shutil.rmtree(K,ignore_errors=True); os.makedirs(W); os.makedirs(K+'/content'); shutil.copytree('dist',K+'/public/concepts/basta')
u='/work/basta/'
def sv(src,n,widths,q=84):
    i=Image.open(S+src).convert('RGB');out=[]
    for w in widths:
        j=i if w==i.width else i.resize((w,round(i.height*w/i.width)),Image.LANCZOS); f=n+('' if w==widths[-1] else f'-{w}')+'.webp'; j.save(W+f,quality=q,method=6); out.append(f'{u}{f} {w}w')
    return i.size,', '.join(out)
def im(src,n,alt): (w,h),ss=sv(src,n,[1440,2880]); return dict(src=f'{u}{n}.webp',alt=alt,width=w,height=h,srcset=ss)
def sec(l,t,b,i): return dict(label=l,title=t,body=b,layout='full',images=[i])
c=Image.open(S+'cover.png').convert('RGB'); c.save(W+'cover-2880x1370.jpg',quality=88,progressive=True); [c.resize((w,round(1370*w/2880)),Image.LANCZOS).save(W+f'cover-{w}.webp',quality=84,method=6) for w in(1280,1920,2880)]
o=c.resize((1324,630),Image.LANCZOS).crop((62,0,1262,630)); o.save(K+'/public/og-basta.jpg',quality=88)
hero=im('hero.png','hero','A blue canvas school bag with the name Asha on its label, hanging from a brass hook on an orange wall'); (mw,mh),_=sv('herom.png','hero-mobile',[1170])
ph=[('p0','phone-bag','Phone: naming the school bag','Name the bag'),('p2','phone-tin','Phone: filling the pencil tin','Fill the tin'),('p3','phone-books','Phone: covering exercise books in brown paper','Cover the books'),('p5a','phone-pack','Phone: books dropping into the open bag','Pack it')]
P=[]
for s,n,a,cap in ph: (w,h),_=sv(s+'.png',n,[1170]); P.append(dict(src=f'{u}{n}.webp',alt=a,caption=cap,width=w,height=h))
J=dict(slug='basta',title='Basta',year='2026',liveUrl='/concepts/basta/',showOnHome=False,
 homeCard=dict(year='2026',middle='BRAND + INTERACTIVE',right='SELF-INITIATED CONCEPT',title='BASTA',barBackground='#1F49C6',barText='#FFF6E0'),
 workCard=dict(meta='2026 · CONCEPT · BRAND + 3D',line='A school shop where you pack the bag yourself, the night before'),
 cover=dict(alt='A blue canvas school bag on a hook, between the giant letters of the word Basta',width=2880,height=1370,src=u+'cover-2880x1370.jpg',srcset=', '.join(f'{u}cover-{w}.webp {w}w' for w in(1280,1920,2880))),
 hero=dict(desktop=hero,mobile=dict(media='(max-width: 767px), (orientation: portrait)',src=u+'hero-mobile.webp',width=mw,height=mh),titleColor='#1C1A3A',backgroundFallback='#FF9440'),
 tagline='IDENTITY · 3D · INTERACTIVE SHOP',intro='A school shop told as one evening.',description='We made the name, the identity, every 3D object, and a shop where the order is something you pack with your own hands.',
 facts={'Type':'Self-initiated concept','Scope':'Naming, identity, 3D objects, story, website','Built with':'Blender, JavaScript, GSAP','Year':'2026'},
 sections=[
 sec('THE IDEA','The night before school',['Buying school supplies usually means working down a list. We wanted the part people remember: packing the bag the evening before.','Our first version was three bright screens that were only fun to watch. We kept the objects, dropped the rest and set one rule: every action has to change what ends up in the bag.','Basta is the Nepali and Hindi word for a school bag. This one starts empty at half past five. Type a child’s name and it appears on the label straight away.'],im('w0.png','screen-bag','Website: a blue school bag labelled Asha, with fields for a name and class')),
 sec('THE LOOK','Fat letters, brown paper, school ink',['The look comes from the stationery: lettering as round as a new eraser, a label from the front of an exercise book, and folder tabs for the menu.','The colours are the evening. One wall changes from late sun to night and back to morning, so you always know how close bedtime is.'],im('case_look.png','board-look','The Basta wordmark, a handwritten name label in English and Nepali, three typefaces and seven wall colours with their times')),
 sec('A PENCIL OF THEIR OWN','Turn it, then stamp it',['Choose a colour and turn the pencil in the sharpener. The shaving comes off in one piece, with the paint still on its edge. Then the name goes on in gold, a letter at a time.'],im('w1a.png','screen-pencil','Website: a blue pencil turning in a metal sharpener, with a curl of wood shaving')),
 sec('THREE CLASSES','Pick a class and the evening changes',['Class 1 packs crayons, a glue stick and a rhymes book. Class 6 gets the first geometry set. Class 10 needs real ink, an exam clipboard and six subjects.','Each class has its own shelf, books, bill and bag weight. Change your mind later and anything the new list does not use goes back to the shop.'],im('c/wc0_2.png','screen-class-1','Website: the Class 1 tin with crayons, a paintbrush, a glue stick, an eraser and a sharpener')),
 sec('THE TIN','The basket is the product',['There is no cart page. Things are dragged or tapped from the shelf into the tin, and land with their own weight. The class list shows what is still needed. Samosa money is free, and optional.'],im('w2.png','screen-tin','Website: an open red pencil tin with times tables in its lid, above a shelf of stationery')),
 sec('THE BOOKS','Brown paper, one label each',['Covering new exercise books in brown paper is a yearly ritual in many South Asian homes. Tap a book and the paper folds over it. The label already knows the name, class and subject.'],im('w3.png','screen-books','Website: exercise books, some covered in brown paper with handwritten labels')),
 sec('THE CHECK','See the gap before you pay',['Everything is laid out from above next to the bill. Anything missing from the class list shows as a pale shape, and one tap adds it. It does the job of a checkout, but you check with your eyes.'],im('c/wc2_4.png','screen-check','Website: the Class 10 order laid out from above on purple, with ink, a clipboard and a handwritten bill')),
 sec('THE OBJECTS','Every object is ours',['Nothing here is a stock photo or a downloaded model. We built each thing in Blender, measured in centimetres, so a ruler fits the tin and an exam clipboard does not. It slides underneath instead.','The jokes are printed on them: a coin worth ten samosas, and an exam paper that begins with “Do not panic.”'],im('case_objects.png','board-objects','Stationery on purple: clipboard, pencil, ruler, protractor, ink, set square, compass, glue stick, pens, eraser, sharpener and a samosa coin')),
 sec('PACKING','You do the last part yourself',['Hold the button and the books and tin drop in while the weight climbs. Let go and it waits. Then the flap closes over your own order.'],im('w5a.png','screen-pack','Website: a covered book dropping into the open bag at night')),
 sec('THE ENDING','Seven in the morning',['The wall turns from night to sunlight and the bag is on the hook. Ring the bell and it leaves for school. The empty hook is the last thing you see.'],im('w6b.png','screen-morning','Website: the bag leaving a yellow wall beside the word Bye'))],
 phones=dict(title='On a phone',images=P),
 palette=[['Half past five','#FF9440'],['Bag blue','#1F49C6'],['Tin red','#D8261A'],['Nine at night','#6B1233'],['Morning','#FFC420'],['Label paper','#FFF6E0']],
 disclaimer='Self-initiated concept by RASH Studio. Basta is not a real shop: prices are examples, and nothing is ordered or charged. All objects were modelled and rendered for this project.',
 seo=dict(title='Basta · RASH Studio',description='A self-initiated concept: a school shop told as one evening, where you name, fill and pack the bag yourself.',ogImage='/og-basta.jpg'))
u_=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}
extra=[k for k in u_ if k not in J]; print('keys in Ukalo not here:',extra)
json.dump(J,open(K+'/content/project.json','w'),ensure_ascii=False,indent=2)
shutil.copy('kit/PROMPT.md',K+'/PROMPT.md')
def walk(x):
    if isinstance(x,dict): [walk(v) for v in x.values()]
    elif isinstance(x,list): [walk(v) for v in x]
    elif isinstance(x,str) and x.startswith(('/work/','/og')):
        for p in x.split(', '): assert os.path.exists(K+'/public'+p.split(' ')[0]),p
walk(J); print('all image paths exist')

import subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
R="/tmp/claude-0/s/159616377518/scratchpad/yen/"
C={"woods":("видео/Michael Woods/In the line of duty 4 ( Donnie Yen vs Michael Woods )_EDIT.mp4",[12,20,52,76,104,128,196]),
"miura":("видео/General Miura/1_EDIT.mp4",[44,56,68,84,100,120,148]),
"wu7":("видео/Wu Jing/11_EDIT.mp4",[28,48,60,76,84,104,116]),
"wu6":("видео/Wu Jing/1.mp4",[32,52,64,84,100,108,116]),
"wang":("видео/Wang Bao/Kung Fu Killer - Final Scene (Donnie Yen vs Wang Bao Qiang).mp4",[8,28,40,60,76,92,112,128]),
"adk":("видео/Scott Adkins/The_Final_Battle__Donnie_Yen_vs_Scott_Adkins_in_IP_MAN_4__The_Finale.mp4",[8,20,60,72,84,136,168]),
"shal":("видео/Даррен Шалави/1_EDIT.mp4",[116,128,156,228,392,452,488,512]),
"sam":("видео/Sammo hung/Donnie Yen vs Sammo Hung HQ.mp4",[8,40,56,76,84,100,124,136])}
f=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",20)
for k,(p,ws) in C.items():
    cells=[]
    for w in ws:
        os.makedirs(R+"tmp",exist_ok=True)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(w),"-i",R+p,"-t","5","-vf","fps=1,scale=256:144","-frames:v","5",R+"tmp/f%d.png"],check=True)
        for i in range(5):
            try: im=Image.open(R+f"tmp/f{i+1}.png").convert("RGB")
            except: im=Image.new("RGB",(256,144))
            d=ImageDraw.Draw(im); d.text((3,3),str(w+i),font=f,fill=(255,255,0)); cells.append(im)
            if os.path.exists(R+f"tmp/f{i+1}.png"): os.remove(R+f"tmp/f{i+1}.png")
    cols=10; rows=(len(cells)+cols-1)//cols; sh=Image.new("RGB",(cols*258,rows*146))
    for i,c in enumerate(cells): sh.paste(c,((i%cols)*258,(i//cols)*146))
    sh.save(R+f"cs2/w_{k}.png"); print(k)

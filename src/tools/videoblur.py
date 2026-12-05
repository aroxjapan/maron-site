import sys,os,cv2,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import faceblur as F
src,dst=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(src);fps=cap.get(cv2.CAP_PROP_FPS) or 30
w0,h0=int(cap.get(3)),int(cap.get(4));W=720;H=int(round(h0*W/w0/2)*2)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',dst],stdin=subprocess.PIPE)
hist=[];n=0
while True:
    ok,fr=cap.read()
    if not ok: break
    fr=cv2.resize(fr,(W,H));hist.append(F.faces(fr,0.4,True));hist=hist[-8:]
    for fs in hist:
        for b in fs: F.light(fr,b)
    p.stdin.write(fr.tobytes());n+=1
p.stdin.close();p.wait();print(dst,n)

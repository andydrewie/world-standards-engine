from pathlib import Path
import sys,subprocess as sp
folder=Path(sys.argv[1])
for name,shots in [('pen',['NIB','FOLD']),('fracture',['BREAK','NIB'])]:
 args=['ffmpeg','-loglevel','error','-y']
 for g in shots:args+=['-i',str(folder/(g+'0.mkv'))]
 args+=['-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0,fps=30,format=yuv420p','-c:v','libx264','-crf','20','-threads','2','previews/'+name+'.mp4']
 sp.run(args,check=True)

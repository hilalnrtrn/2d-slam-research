"""Stage 4 figures and moving EKF-SLAM GIFs; independent of earlier helpers."""
from pathlib import Path
import math
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from simulator.lidar import Lidar
ROOT=Path(__file__).resolve().parents[1]; FIG=ROOT/'results'/'figures'
def figure(run,title,samples,truth_marks,est_marks):
	p=FIG/f'{run}.png'; f,a=plt.subplots(1,3,figsize=(16,5),dpi=130); t=[s['t'] for s in samples]
	for key,col,style in [('gt','#1261a0','-'),('odom','#e07a20','--'),('ekf','#258f5a','-')]: a[0].plot([s[key][0] for s in samples],[s[key][1] for s in samples],style,color=col,label=key.upper())
	a[0].scatter([m[0] for m in truth_marks.values()],[m[1] for m in truth_marks.values()],marker='*',c='black',label='True landmarks'); a[0].scatter([m[0] for m in est_marks.values()],[m[1] for m in est_marks.values()],marker='x',c='green',label='EKF landmarks'); a[0].set(xlabel='X (m)',ylabel='Y (m)',title='Trajectory and map');a[0].axis('equal');a[0].legend(fontsize=7)
	for key,col,label in [('oe','#e07a20','Odometry'),('ee','#258f5a','EKF-SLAM')]:a[1].plot(t,[s[key] for s in samples],color=col,label=label)
	a[1].set(xlabel='Time (s)',ylabel='Position error (m)',title='Position error');a[1].legend()
	for key,col,label in [('oa','#e07a20','Odometry'),('ea','#258f5a','EKF-SLAM')]:a[2].plot(t,[abs(s[key]) for s in samples],color=col,label=label)
	a[2].set(xlabel='Time (s)',ylabel='Orientation error (rad)',title='Orientation error');a[2].legend()
	for x in a:x.grid(True,linestyle=':',alpha=.5)
	f.suptitle(title);f.tight_layout();f.savefig(p,bbox_inches='tight');plt.close(f);return p
def gif(run,title,samples,marks,show=False):
	p=FIG/f'{run}.gif'; idx=list(range(0,len(samples),max(1,math.ceil(len(samples)/30)))); f,ax=plt.subplots(figsize=(6,5),dpi=60); lid=Lidar(math.pi,31,8)
	def up(k):
		ax.clear();s=samples[idx[k]]
		for key,c,st in [('gt','#1261a0','-'),('odom','#e07a20','--'),('ekf','#258f5a','-')]:ax.plot([z[key][0] for z in samples[:idx[k]+1]],[z[key][1] for z in samples[:idx[k]+1]],st,color=c,label=key.upper())
		ax.scatter([v[0] for v in marks.values()],[v[1] for v in marks.values()],marker='*',c='black',label='Landmarks')
		gx,gy,th=s['gt'];
		for ang in [th-math.pi/2+i*math.pi/30 for i in range(31)]:ax.plot([gx,gx+8*math.cos(ang)],[gy,gy+8*math.sin(ang)],color='#d4a500',alpha=.22,lw=.5)
		ax.scatter(gx,gy,c='#1261a0',s=50,label='Actual robot');ax.scatter(s['ekf'][0],s['ekf'][1],c='#258f5a',marker='x',s=55,label='EKF estimate');ax.set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',xlim=(-1,18),ylim=(-1,14),title=f'{title} t={s["t"]:.1f}s; odo={s["oe"]:.2f}m; ekf={s["ee"]:.2f}m');ax.legend(fontsize=7);ax.grid(True,linestyle=':')
	a=FuncAnimation(f,up,frames=len(idx),interval=100);a.save(p,writer=PillowWriter(fps=8));
	if show:plt.show()
	plt.close(f);return p

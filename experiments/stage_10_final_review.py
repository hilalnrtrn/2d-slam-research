"""Supplement saved results with exposure-aligned encoder/gyro diagnostics.

Original per-run diagnostic compares endpoint encoder omega with exposure gyro.
This addendum uses the same exposure for both and keeps all originals intact.
"""
import csv
import json
import math
import time
import statistics
from pathlib import Path
import tempfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image,ImageDraw
from experiments.stage_10_engine import DATA,FIG,load,dump,truth,sha,exposures
from experiments.stage_10_reporting import preservation,write_csv,DOCS
from experiments.stage_10_validation import run
from simulator.physical_imu import IMUConfig,PhysicalIMU

def main():
    start=time.perf_counter();m=load(load(DATA/'stage_10_progress.json')['manifest']);assert m['status']=='COMPLETED';tag=m['id']
    audit=load(m['audit']);assert audit['result']=='PASS'
    for path,expected in audit['artifact_sha256'].items():assert sha(path)==expected,path
    aligned=[];sample=None
    for entry in m['entries']:
        if entry['trajectory']!='slip':continue
        a=load(entry['artifact']);b=truth(a['truth_path']);increments=np.array([r['encoder_dtheta_rad'] for r in b['rows']]);angles=np.r_[0.,np.cumsum(increments)]
        def angle(t):
            u=t/.1;k=min(int(round(u)) if abs(u-round(u))<1e-8 else int(u),len(increments)-1);return angles[k]+(u-k)*increments[k]
        values=[];during=[];outside=[];series=[]
        with Path(a['csv']).open(encoding='utf-8') as f:
            for z in csv.DictReader(f):
                t=float(z['time_s']);dt=float(z['exposure_s']);enc=(angle(t)-angle(t-dt))/dt
                # Label exposure by actual midpoint slip profile.
                k=min(int((t-dt/2)/.1),len(b['rows'])-1);r=b['rows'][k];slipping=r['left_slip']>0 or r['right_slip']>0
                if z['gyro_rad_s']=='':continue
                gyro=float(z['gyro_rad_s']);diff=enc-gyro;values.append(diff);(during if slipping else outside).append(diff)
                series.append((t,enc,gyro,diff,slipping))
        rms=lambda v:float(np.sqrt(np.mean(np.square(v)))) if v else None
        aligned.append(dict(run_id=a['run_id'],configuration=a['configuration']['name'],seed=a['seed'],exposure_aligned_omega_rmse_rad_s=rms(values),during_slip_omega_rmse_rad_s=rms(during),outside_slip_omega_rmse_rad_s=rms(outside),available_exposures=len(values),definition='Both gyro and encoder are averages over exactly[t-dt,t]. Slip label refers to exposure midpoint; intervals may cross slip boundaries.'))
        if a['configuration']['name']=='ideal':sample=series
    path=DATA/f'stage_10_synchronized_encoder_imu_{tag}.csv';assert not path.exists();write_csv(path,aligned)
    ideal=next(x for x in aligned if x['configuration']=='ideal')
    # Offset exposure analytically: spin fixed omega, a_world=0 at center.
    spin=m['truth_cache']['spin']['path'];e=exposures(spin,50.,.2,.1)[10]
    t,dt,theta,w,aw,offset,*_=e
    expected_scale=2*math.sin(w*dt/2)/dt
    # Constant rotation offset acceleration is -omega*(2sin(omega dt/2)/dt)*R(theta)r.
    rx=.2*math.cos(theta)-.1*math.sin(theta);ry=.2*math.sin(theta)+.1*math.cos(theta)
    assert np.allclose(offset,[-w*expected_scale*rx,-w*expected_scale*ry],atol=1e-10)
    fig,ax=plt.subplots(figsize=(9,4.5));v=np.array(sample)
    ax.plot(v[:,0],v[:,1],label='Encoder exposure mean');ax.plot(v[:,0],v[:,2],label='Actual-ground IMU exposure mean');ax.plot(v[:,0],v[:,3],label='Synchronized encoder minus IMU')
    ax.set(xlabel='Time (s)',ylabel='rad/s',title='Slip comparison with exactly matched integration intervals');ax.grid(alpha=.25);ax.legend();fig.tight_layout();png=FIG/f'stage10_21_synchronized_slip_{tag}.png';assert not png.exists();fig.savefig(png,dpi=150);plt.close(fig)
    validation=run()
    for dt in [.01,.1]:
        s=PhysicalIMU(IMUConfig(accel_noise_std_m_s2=.3),123)
        values=[s.measure((k+1)*dt,dt,0,0,(0,0)) for k in range(12000)]
        for axis in ['ax_m_s2','ay_m_s2']:assert abs(statistics.stdev(z[axis] for z in values)-.3)<.012
    for dt in [.1,.02]:
        values=[]
        for seed in range(500):
            s=PhysicalIMU(IMUConfig(accel_rw_m_s2_sqrt_s=.02),seed)
            for k in range(round(1/dt)):z=s.measure((k+1)*dt,dt,0,0,(0,0))
            values.append(z['ax_bias_m_s2'])
        assert abs(statistics.variance(values)/.0004-1)<.2
    validation['additional_accel_white_RW_scaling']='PASS'
    preserved=preservation(m)
    review=dict(result='PASS',suite_id=tag,analytical_validation=validation,offset_exposure_analytical_check='PASS',synchronized_encoder_imu_ideal=ideal,
        clarification='Original encoder_imu_omega_rmse_rad_s compares encoder endpoint twist with preceding IMU exposure average and can include boundary timing mismatch. Use this supplementary synchronized CSV for quantitative encoder/IMU comparison. Original histories and metrics are preserved.',
        plots='Original stochastic signal/time plots show seed101, deterministic plots n1. Accuracy/runtime plot aggregates all seeds. Figure21 is exposure-aligned.',
        historical_integrity='PASS',preserved_original_files=preserved,
        phase_wall_s=m['phase_wall_s'],active_invocations_wall_s=m['active_wall_s'],sources={str(p):sha(p) for p in [Path('simulator/physical_imu.py'),*Path('experiments').glob('stage_10*.py'),Path('experiments/exp_09_imu.py')]},
        timing_accounting_note=m.get('reporting_retry_note'),
        per_run_dispatch_status_note='Per-run task status field is a dispatch snapshot (RUNNING). Final execution status is the resumable manifest COMPLETED and per-run validation PASS; all504 rows are audited.',
        final_acceptance='ACCEPTED_FOR_DECLARED_STAGE10_PLANAR_IMU_SCOPE',next_roadmap_stage='Stage11 sensor fusion, not implemented',artifacts=[str(path),str(png)])
    reviewpath=DATA/f'stage_10_final_scientific_review_{tag}.json';assert not reviewpath.exists()
    note=f'\n\n### Stage10 final synchronized review — {tag}\n\n504runs complete; all acceptance checks PASS. Original encoder/IMU omega diagnostic compared endpoint encoder twist with preceding exposure-mean gyro; at boundaries this includes a timing mismatch. Use `{path}` for the authoritative synchronized comparison, with both averages on[t-dt,t]. Original records preserved. Ideal slip track synchronized RMS={ideal["exposure_aligned_omega_rmse_rad_s"]:.9f}rad/s, during-slip RMS={ideal["during_slip_omega_rmse_rad_s"]:.9f}rad/s, outside-slip RMS={ideal["outside_slip_omega_rmse_rad_s"]:.9f}rad/s. `{png}` visualizes the aligned signals. No slip detector/fusion claim.\n\nNoise/RW validation expanded to both accelerometer axes and gyro, with discrete variance scaling; constant-spin offset exposure matches analytical integrated centripetal acceleration. Original signal plots use seed101; runtime scatter aggregates all seeds.21PNGs and6GIFs total. Numerical matrix={m["phase_wall_s"]["numerical_matrix"]:.6f}s, visualization={m["phase_wall_s"]["visualization"]:.6f}s, documentation={m["phase_wall_s"]["documentation"]:.6f}s,validation={m["phase_wall_s"]["validation"]:.6f}s,active main invocations={m["active_wall_s"]:.6f}s.\n\nFinal review `{reviewpath}`; Stage10 accepted within declared limitations. Next Stage11 sensor fusion remains unstarted.\n'
    for p in [Path(m['scientific_report']),*(Path('documentation')/name for name in DOCS)]:
        with p.open('a',encoding='utf-8') as f:f.write(note)
    # Report Markdown deliberately appended: retain original audit hash as pre-addendum evidence.
    review['final_scientific_report_sha256']=sha(m['scientific_report'])
    review['original_acceptance_audit_sha256']=sha(m['audit'])
    review['supplementary_artifact_sha256']={str(path):sha(path),str(png):sha(png)}
    with Image.open(png) as im:im.verify()
    review['review_postprocessing_wall_s']=time.perf_counter()-start;dump(reviewpath,review);preservation(m)
    m['final_scientific_review']=str(reviewpath);m['supplementary_artifacts']=[str(path),str(png),str(reviewpath)];dump(m['path'],m)
    progress=load(DATA/'stage_10_progress.json');progress['final_scientific_review']=str(reviewpath);progress['next_exact_action']='Stage10 accepted with documented planar/exposure/IMU-only limitations. Next sequential roadmap stage11 sensor fusion, not started.';dump(DATA/'stage_10_progress.json',progress)
    # Contact sheets for actual human visual review, outside scientific artifact directories.
    pngs=sorted(FIG.glob(f'stage10*{tag}.png'))
    for batch in range(4):
        sheet=Image.new('RGB',(1500,1080),'white');draw=ImageDraw.Draw(sheet)
        for i,p in enumerate(pngs[batch*6:(batch+1)*6]):
            with Image.open(p) as im:
                im.thumbnail((740,335));x=(i%2)*750;y=(i//2)*360;sheet.paste(im,(x,y+22));draw.text((x+3,y+2),p.stem,fill='black')
        sheet.save(Path(tempfile.gettempdir())/f'stage10_contact_{batch}.png')
    sheet=Image.new('RGB',(1650,1080),'white')
    for i,p in enumerate(sorted(FIG.glob(f'stage10*{tag}.gif'))):
        with Image.open(p) as im:
            im.seek(im.n_frames//2);im=im.convert('RGB');im.thumbnail((820,350));sheet.paste(im,((i%2)*825,(i//2)*360))
    sheet.save(Path(tempfile.gettempdir())/'stage10_gif_contact.png')
    print(json.dumps(review,indent=2))

if __name__=='__main__':main()

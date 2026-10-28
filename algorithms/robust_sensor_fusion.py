"""Observable innovation gating; no fault labels or truth in the interface."""
import math
import numpy as np
from algorithms.sensor_fusion import FusionEKF
from simulator.landmark_observations import wrap

class GatedFusionEKF(FusionEKF):
    def __init__(self,thresholds,*args):
        super().__init__(*args);self.thresholds=dict(thresholds);self.decisions=[];self.context=None
    def update(self,z,h,H,R,sensor,bearing_index=None):
        e=np.asarray(z)-np.asarray(h)
        if bearing_index is not None:e[bearing_index]=wrap(e[bearing_index])
        S=H@self.P@H.T+R;nis=float(e@np.linalg.solve(S,e));threshold=self.thresholds[sensor];accept=nis<=threshold
        self.decisions.append(dict(context=self.context,sensor=sensor,nis=nis,dof=len(e),threshold=threshold,accepted=accept))
        if accept:super().update(z,h,H,R,sensor,bearing_index)
    # Existing landmark initialization has no independent innovation; deliberately
    # no gate/oracle quality inference is fabricated for a new unknown map point.

def classify_recovery(rows,restoration_s,position_threshold=.5,heading_threshold=.2,window_samples=50):
    if restoration_s is None:return dict(classification='not_evaluable',latency_s=None,reason='No fault/restoration interval')
    eligible=[r for r in rows if r['time_s']>=restoration_s-1e-8]
    if len(eligible)<window_samples:return dict(classification='not_evaluable',latency_s=None,reason='Insufficient post-restoration window')
    for start in range(len(eligible)-window_samples+1):
        window=eligible[start:start+window_samples]
        if all(r['position_error_m']<position_threshold and abs(r['heading_error_rad'])<heading_threshold for r in window):
            return dict(classification='already_within_threshold' if start==0 else 'recovered_after_restoration',latency_s=max(0.,eligible[start]['time_s']-restoration_s),reason='Both errors held below thresholds for50consecutive50Hz outputs')
    return dict(classification='not_recovered',latency_s=None,reason='No qualifying consecutive window before end')

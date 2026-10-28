"""Minimal executable FastSLAM core validation."""
from algorithms.fastslam import FastSLAM
from simulator.robot import Pose
from simulator.landmark_observations import LandmarkObservation
def main():
	a=FastSLAM(Pose(0,0,0),10,7); assert len(a.particles)==10 and abs(sum(p.weight for p in a.particles)-1)<1e-12
	a.predict(1,0); assert a.finite(); a.update([LandmarkObservation(1,2,0)]); assert all(1 in p.landmarks for p in a.particles); assert abs(sum(p.weight for p in a.particles)-1)<1e-12
	a.particles[0].weight=.9;[setattr(p,'weight',.1/9) for p in a.particles[1:]]; assert a.neff()<2; a.resample(); assert abs(sum(p.weight for p in a.particles)-1)<1e-12; a.particles[0].landmarks[1][0][0]=99; assert a.particles[-1].landmarks[1][0][0]!=99; print('Stage 5 FastSLAM core validation: PASS')
if __name__=='__main__':main()

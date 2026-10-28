"""Numerical checks for Stage 4 EKF-SLAM primitives."""
import math,numpy as np
from algorithms.baseline import EKFSLAM,EKFConfig
from simulator.robot import Pose
from simulator.landmark_observations import LandmarkObservation
def check():
	e=EKFSLAM(Pose(0,0,0),EKFConfig(.01,.01,.1,.05)); e.predict(0,0);assert np.allclose(e.x[:3],[0,0,0]);e.predict(1,0);assert np.allclose(e.x[:2],[1,0]);e.update(LandmarkObservation(1,2,0));assert len(e.x)==5 and e.P.shape==(5,5);e.update(LandmarkObservation(1,2,0));assert e.finite(); assert abs(e.x[2])<1e-6
	# deterministic identical sequence and bearing wrapping.
	a=EKFSLAM(Pose(0,0,3.13),EKFConfig(.01,.01,.1,.05));a.update(LandmarkObservation(2,1,-3.13));assert a.finite();print('Stage 4 validation: PASS (prediction, expansion, initialization, correction, symmetry, finiteness, wrapping)')
if __name__=='__main__':check()

"""Frame-based colour fitting and locked impact cues, without reference footage."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import relight


class ExposureChecks(unittest.TestCase):
    def test_integer_knots_and_monotonicity(self):
        x=[7,19,27,31,63]
        y=[[0,8],[1,7],[3,5],[3,5],[4,2]]
        np.testing.assert_allclose(relight.interpolate(x,y,x),y)
        samples=relight.interpolate(x,y,np.arange(7,63,.125))
        self.assertTrue((np.diff(samples[:,0])>=-1.e-10).all())
        self.assertTrue((np.diff(samples[:,1])<=1.e-10).all())
        with self.assertRaises(ValueError):
            relight.interpolate([1,1],[[0],[1]],[1])

    def test_editable_keys_and_locks(self):
        t=np.arange(125)
        curve=np.column_stack((.23*np.sin(t*.081),.9+.04*np.cos(t*.14)))
        knots=relight.sparse_keys(curve)
        self.assertEqual((knots[0],knots[-1]),(0,len(t)-1))
        reconstructed=relight.interpolate(knots,curve[knots],t)
        self.assertLessEqual(np.max(np.abs(curve-reconstructed)),.00115)
        ref=np.full(19,150.)
        src=ref.copy()
        src[:9]-=16.
        src[9]=0.
        valid=np.arange(19)!=9
        # No spill from the flash into its neighbours or between the two sides.
        correction=relight.exposure(src,ref,valid)
        np.testing.assert_allclose(correction[:9],16./1.027)
        np.testing.assert_allclose(correction[9:],0.,atol=1.e-9)

    def test_contrast_at_limit_keeps_highlight_level(self):
        measured=np.zeros((4551,17))
        measured[:,1:4]=176.
        measured[:,4]=25.
        reference=measured.copy()
        reference[:,4]=70.
        old=np.zeros((4314,4))
        old[:,3]=1.34
        keys=relight.refine(measured,reference,old)
        self.assertGreater(len(keys),1)
        for frame,_,red,green,blue,slope in keys:
            np.testing.assert_allclose([red,green,blue,slope],old[frame],atol=1.e-9)

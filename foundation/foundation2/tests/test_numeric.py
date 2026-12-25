import unittest
import numpy as np
from analysis.numeric import matrix, logistic, sample, distances, filters

class NumericChecks(unittest.TestCase):
    def test_standard_curve(self):
        x = np.linspace(-8, 8, 101)
        np.testing.assert_allclose(logistic(x) + logistic(-x), 1)
        self.assertTrue(np.all(np.diff(logistic(x)) > 0))

    def test_parameters(self):
        self.assertEqual(logistic(2, L=2, x0=2), 1)
        self.assertGreater(logistic(1, k=2), logistic(1))
        self.assertAlmostEqual(logistic(100, L=2), 2)

    def test_slice(self):
        center, *_ = matrix()
        np.testing.assert_array_equal(center, np.arange(100).reshape(10,10)[3:7,3:7])

    def test_mask_and_scale(self):
        _, m, v, p = matrix()
        self.assertEqual((v, p), (60, (7,5)))
        self.assertEqual(m.dtype.kind, "f")
        np.testing.assert_allclose(m.ravel(), np.r_[np.arange(76)*.8, np.zeros(24)])

    def test_distances(self):
        a,b,d,mins,ids = sample()
        self.assertEqual((a.shape,b.shape,d.shape), ((5,2),(8,2),(5,8)))
        ref = np.linalg.norm(a[:,None,:]-b,axis=2)
        np.testing.assert_allclose(d,ref)
        np.testing.assert_allclose(mins,ref.min(axis=1))
        np.testing.assert_array_equal(ids,np.where(ref.min(axis=0)<20)[0])

    def test_seed(self):
        _, b, _, _, ids = sample()
        np.testing.assert_array_equal(ids,[5,7])
        np.testing.assert_array_equal(b[3:5],[[96,7],[96,7]])

    def test_strict_boundary(self):
        _, _, ids = distances(np.array([[0,0]]),np.array([[12,16],[3,4]]))
        self.assertEqual(ids.tolist(),[1])

    def test_channels(self):
        rgb,_,sat,_,_ = filters()
        self.assertEqual(rgb.shape,(200,300,3))
        np.testing.assert_array_equal(rgb,np.repeat(rgb[:,:,:1],3,axis=2))
        np.testing.assert_allclose(sat,rgb,atol=1e-10)

    def test_sepia(self):
        rgb,sepia,*_ = filters()
        np.testing.assert_allclose(sepia,np.minimum(rgb*[1.351,1.203,.937],255))

    def test_saturation(self):
        _,sepia,_,enhanced,_ = filters()
        lum = sepia @ np.array([.299,.587,.114])
        np.testing.assert_allclose(enhanced,np.clip(1.5*sepia-.5*lum[:,:,None],0,255))

    def test_borders(self):
        rgb,_,_,_,border=filters()
        t=np.arange(20)[None,:,None]/19
        np.testing.assert_allclose(border[:,:20],rgb[:,:20]*t)
        np.testing.assert_allclose(border[:,-20:],rgb[:,-20:]*(1-t)+255*t)
        np.testing.assert_array_equal(border[:,20:-20],rgb[:,20:-20])

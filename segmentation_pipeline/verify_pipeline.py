import unittest
import numpy as np
import cv2
from roi_sam2_pipeline import GeometryUtils

class TestPipelineGeometry(unittest.TestCase):
    def setUp(self):
        self.H, self.W = 1000, 1000
        self.roi = (100, 200, 300, 400) # x, y, w, h
        self.image = np.zeros((self.H, self.W, 3), dtype=np.uint8)
        
    def test_crop_roi(self):
        crop = GeometryUtils.crop_roi(self.image, self.roi)
        self.assertEqual(crop.shape, (400, 300, 3))
        
    def test_project_mask_placement(self):
        # Create a mask that is all ones in the ROI
        mask_roi = np.ones((400, 300), dtype=bool)
        
        full_mask = GeometryUtils.project_mask(mask_roi, (self.H, self.W), self.roi)
        
        # Check that the ROI area in full_mask is True
        roi_area = full_mask[200:600, 100:400]
        self.assertTrue(np.all(roi_area))
        
        # Check that outside is False
        full_mask_copy = full_mask.copy()
        full_mask_copy[200:600, 100:400] = False
        self.assertFalse(np.any(full_mask_copy))

if __name__ == '__main__':
    unittest.main()

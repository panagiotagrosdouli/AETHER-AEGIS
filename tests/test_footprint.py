import unittest
from aether_aegis.footprint import erode_free


class FootprintTests(unittest.TestCase):
    def test_zero_radius(self):
        cells = {(0,0,0),(1,0,0)}
        self.assertEqual(erode_free(cells,.05,0),cells)

    def test_narrow_corridor(self):
        cells = {(x,0,0) for x in range(20)}
        self.assertEqual(erode_free(cells,.05,.25),set())

    def test_observed_area_and_unknown(self):
        cells = {(x,y,0) for x in range(21) for y in range(21)}
        safe = erode_free(cells,.05,.25)
        self.assertIn((10,10,0),safe)
        self.assertNotIn((0,10,0),safe)
        cells.remove((10,11,0))
        self.assertNotIn((10,10,0),erode_free(cells,.05,.25))

    def test_monotonic_and_invalid(self):
        cells = {(x,y,0) for x in range(21) for y in range(21)}
        self.assertLessEqual(erode_free(cells,.05,.25),erode_free(cells,.05,.10))
        for resolution,radius in [(0,.25),(.05,-1),(.05,float('nan')),(.001,100)]:
            with self.assertRaises(ValueError):
                erode_free(cells,resolution,radius)

import sqlite3
import struct
import unittest
from audit_rtabmap_db import pose,png_shape,inspect

I=struct.pack('<12f',1,0,0,0,0,1,0,0,0,0,1,0)
P=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',640,480,8,6)+bytes(7)


def fixture():
    c=sqlite3.connect(':memory:')
    c.executescript('''CREATE TABLE Admin(version,opt_cloud,opt_poses,opt_ids,opt_map); CREATE TABLE Node(id,map_id,weight,stamp,pose,ground_truth_pose); CREATE TABLE Data(id,image,depth,calibration); CREATE TABLE Link(from_id,to_id,type,transform,information_matrix); CREATE TABLE Feature(node_id,depth_x,depth_y,depth_z);''')
    c.execute('INSERT INTO Admin VALUES(?,?,?,?,?)',('0.23.14',None,None,None,None))
    for i in (1,2):
        c.execute('INSERT INTO Node VALUES(?,?,?,?,?,?)',(i,0,0,float(i),I,bytes(48)))
        c.execute('INSERT INTO Data VALUES(?,?,?,?)',(i,b'rgb',P,b'cal'))
    c.execute('INSERT INTO Link VALUES(?,?,?,?,?)',(1,2,1,I,bytes(288)))
    c.execute('INSERT INTO Feature VALUES(?,?,?,?)',(1,0.,0.,1.))
    return c


class Tests(unittest.TestCase):
    def test_pose(self):
        self.assertEqual(pose(I),(0.,0.,0.));self.assertIsNone(pose(bytes(48),True))
        for bad in (b'',bytes(48),struct.pack('<12f',-1,0,0,0,0,1,0,0,0,0,1,0)):
            with self.assertRaises(ValueError): pose(bad)
    def test_png(self):
        self.assertEqual(png_shape(P),(640,480,8,6))
        with self.assertRaises(ValueError): png_shape(P[:25])
    def test_duplicate_payload(self):
        with fixture() as c:
            r=inspect(c);self.assertEqual(r['unique_depth_payloads'],1);self.assertEqual(r['structural_connected_components'],1);self.assertEqual(r['nonnull_ground_truth_poses'],0)
    def test_null_link(self):
        with fixture() as c:
            c.execute('UPDATE Link SET transform=?',(bytes(48),))
            r=inspect(c);self.assertEqual(r['null_link_transforms'],1);self.assertEqual(r['valid_link_transforms'],0)
    def test_dangling(self):
        with fixture() as c:
            c.execute('UPDATE Link SET to_id=3')
            with self.assertRaises(ValueError): inspect(c)
    def test_missing_data(self):
        with fixture() as c:
            c.execute('DELETE FROM Data WHERE id=2')
            with self.assertRaises(ValueError): inspect(c)
    def test_nonmonotonic(self):
        with fixture() as c:
            c.execute('UPDATE Node SET stamp=0 WHERE id=2')
            with self.assertRaises(ValueError): inspect(c)

if __name__=='__main__': unittest.main()

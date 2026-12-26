import unittest
import app as a


class Tests(unittest.TestCase):
    def test_reclaim(self):
        db = a.connect(":memory:")
        self.addCleanup(db.close)
        a.submit(db,"a",2)
        old = a.claim(db,0)
        self.assertIsNone(a.claim(db,1))
        new = a.claim(db,31)
        self.assertEqual(a.finish(db,"a",old[2],.1),0)
        self.assertEqual(a.finish(db,"a",new[2],.7),1)

    def test_duplicate(self):
        db = a.connect(":memory:")
        self.addCleanup(db.close)
        a.submit(db,"a",2)
        with self.assertRaises(ValueError):
            a.submit(db,"a",3)

    def test_parallel_replay(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = folder+"/q.db"
            db = a.connect(path)
            for i in range(12):
                a.submit(db,str(i),i)
            db.close()
            self.assertEqual(a.run(path,2),12)
            self.assertEqual(a.run(path,2),0)

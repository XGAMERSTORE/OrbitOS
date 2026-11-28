import sys, unittest, tempfile, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_rom import prepare

class Preparation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.stock=self.root/'stock'; (self.stock/'app').mkdir(parents=True)
        self.prop=self.stock/'build.prop'; self.prop.write_text('ro.product.model=A1612\nro.product.cpu.abi=mips\nro.build.version.sdk=22\n')
        self.apk=self.root/'watch.apk'; self.out=self.root/'out'
        with zipfile.ZipFile(self.apk,'w') as z: z.writestr('AndroidManifest.xml','dummy fixture'); z.writestr('classes.dex','dummy fixture')
    def test_copy(self):
        result=prepare(self.stock,self.apk,self.out,'A1612')
        self.assertEqual(result['model'],'A1612'); self.assertTrue((self.out/'app/OrbitHome/OrbitHome.apk').exists()); self.assertFalse((self.stock/'app/OrbitHome').exists())
    def test_wrong_model(self):
        with self.assertRaises(ValueError): prepare(self.stock,self.apk,self.out,'A1602')
        self.assertFalse(self.out.exists())
    def test_wrong_abi(self):
        self.prop.write_text(self.prop.read_text().replace('mips','arm64-v8a'))
        with self.assertRaises(ValueError): prepare(self.stock,self.apk,self.out,'A1612')
    def test_inside_stock(self):
        with self.assertRaises(ValueError): prepare(self.stock,self.apk,self.stock/'new','A1612')
    def test_existing_out(self):
        self.out.mkdir()
        with self.assertRaises(ValueError): prepare(self.stock,self.apk,self.out,'A1612')
    def test_invalid_apk(self):
        self.apk.write_text('invalid')
        with self.assertRaises(ValueError): prepare(self.stock,self.apk,self.out,'A1612')
    def test_conflicting_model(self):
        self.prop.write_text(self.prop.read_text()+'ro.build.huami.model=A1602\n')
        with self.assertRaises(ValueError): prepare(self.stock,self.apk,self.out,'A1612')
if __name__=='__main__': unittest.main()

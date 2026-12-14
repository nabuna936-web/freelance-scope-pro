from pathlib import Path
import shutil,sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from build_store import checkout_url,build

class StoreTests(unittest.TestCase):
    def test_invalid_checkout_destinations_rejected(self):
        for url in ("javascript:alert(1)","https://afdian.com.evil.invalid/item/1","https://afdian.com/","https://user:pass@afdian.com/item/1","https://afdian.com/item/1?token=private"):
            with self.assertRaises(ValueError):checkout_url(url)

    def test_offline_store_is_explicitly_not_for_sale(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)
            for name in ("spec.json","PRICING.json"):
                shutil.copy2(root/name,target/name)
            r=build(target)
            self.assertEqual(r["state"],"not_activated")
            self.assertFalse(r["actual_order_tested"])
            self.assertIn("disabled",(target/"docs/index.html").read_text(encoding="utf-8"))
            with self.assertRaises(ValueError):build(target,"https://afdian.com/item/example",False)

if __name__=="__main__":unittest.main()


import argparse, hashlib, json, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from asset import compress, inspect, submit
from render import art_data, render, write

class CoverTests(unittest.TestCase):
    def test_templates_and_exports(self):
        for p in sorted((Path(__file__).parent/'examples').glob('*.json')):
            d=json.loads(p.read_text(encoding='utf-8'))
            self.assertIn('viewBox="0 0 1080 1440"',render(d))
            if not shutil.which('inkscape'):
                continue
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)
                write(d,out/'raw','inkscape')
                receipt=compress(out/'raw.png',out/'review','graphic',False)
                self.assertEqual((receipt['width'],receipt['height']),(1080,1440))
                self.assertLess(receipt['bytes'],262144)

    def test_cover_has_no_type_badges_or_decorative_numbering(self):
        from xml.etree import ElementTree
        for p in sorted((Path(__file__).parent/'examples').glob('*.json')):
            d=json.loads(p.read_text())
            texts=[n.text for n in ElementTree.fromstring(render(d)).iter()
                   if n.tag.endswith('}text')]
            self.assertFalse(set(texts) & {'见闻集','练习册','行动','清单','01','02'})
            if d.get('layout') != 'number':
                self.assertFalse(any((v or '').isdigit() for v in texts))

    def test_escaping_and_overflow(self):
        self.assertIn('&lt;script&gt;',render(dict(kind='action',lines=['<script>','练习'])))
        with self.assertRaises(ValueError): render(dict(kind='action',lines=['字'*15,'练习']))

    def test_feature_local_art(self):
        with tempfile.TemporaryDirectory() as td:
            d=json.loads((Path(__file__).parent/'examples/10-feature.json').read_text())
            art=Path(td)/'art.png'
            Image.new('RGB',(920,510),'navy').save(art)
            txt=render(d,art_data(art))
            self.assertIn('data:image/jpeg;base64,',txt)
            with self.assertRaises(ValueError): render(d,'https://example.invalid/asset')
            out=Path(td)/'render'
            if shutil.which('inkscape'):
                write(d,out,'inkscape',art)
                with Image.open(out.with_suffix('.png')) as im:
                    self.assertTrue(all(abs(a-b)<=3 for a,b in zip(im.convert('RGB').getpixel((700,850)),(0,0,128))))

    def test_crop_requires_confirmation_and_removes_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'raw.jpg'
            exif=Image.Exif(); exif[315]='Private name'
            Image.new('RGB',(1200,1400),'navy').save(path,exif=exif)
            with self.assertRaises(ValueError): compress(path,Path(tmp)/'fixed','photo',False)
            result=compress(path,Path(tmp)/'fixed','photo',True)
            with Image.open(result['file']) as im:
                self.assertEqual(im.width*4,im.height*3)
                self.assertNotIn(315,im.getexif())
            with self.assertRaises(ValueError): compress(path,Path(tmp)/'fixed','photo',True)

    def test_exact_delivery_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/'original.png'
            Image.new('RGB',(960,1280),'navy').save(path)
            with self.assertRaisesRegex(ValueError,'1080×1440'):
                compress(path,root/'final','graphic',False,exact=True)
            Image.new('RGB',(1080,1440),'navy').save(path)
            result=compress(path,root/'final','graphic',False,exact=True)
            self.assertEqual((result['width'],result['height']),(1080,1440))
            self.assertLess(result['bytes'],262144)

    def test_upload_guards_and_confirmed_receipt(self):
        with tempfile.TemporaryDirectory() as tmp, patch('asset.subprocess.run') as call:
            path=Path(tmp)/'cover.png'
            Image.new('RGB',(720,960),'green').save(path)
            cfg=argparse.Namespace(allow_public_read=False, reviewed_sha256=inspect(path)['sha256'],agent='codex',request_id='cover-1',replace=None)
            with self.assertRaises(ValueError): submit(path,cfg)
            call.assert_not_called()
            cfg.allow_public_read=True
            original=cfg.reviewed_sha256
            cfg.reviewed_sha256='0'*64
            with self.assertRaises(ValueError): submit(path,cfg)
            call.assert_not_called()
            cfg.reviewed_sha256=original
            rid=hashlib.sha256(cfg.request_id.encode()).hexdigest()
            url=f'https://cover.example.invalid/material/1/practice-assets/{rid}/publication-cover/{original}-cover.png'
            call.return_value.returncode=0
            call.return_value.stdout=json.dumps(dict(url=url,downloadVerified=False))
            with self.assertRaises(ValueError): submit(path,cfg)
            call.return_value.stdout=json.dumps(dict(url=url+'?sig=1',downloadVerified=True))
            with self.assertRaises(ValueError): submit(path,cfg)
            call.return_value.stdout=json.dumps(dict(url=url,downloadVerified=True))
            self.assertEqual(submit(path,cfg)['coverUrl'],url)
            self.assertEqual(call.call_args.args[0][:9],['pracmocli','--env','prod','--base','https://apis.pracmo.com/open/v1','--agent','codex','images','upload-cover'])
            cfg.replace=['track','workbook','book']
            call.return_value.stdout=json.dumps(dict(data=dict(publicationMetadata=dict(coverUrl=url))))
            self.assertTrue(submit(path,cfg)['replaced'])
            self.assertEqual(call.call_args.args[0][7:12],['publication-metadata','replace-cover','track','workbook','book'])

if __name__=='__main__': unittest.main()

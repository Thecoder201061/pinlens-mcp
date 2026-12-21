import unittest, json
from pinroom import render, initial, Capture, record, HERE

class Upgrade(unittest.TestCase):
    def test_responsive(self):
        s=initial()
        ref=json.loads((HERE/'sample.json').read_text())[0]
        for width,size in [(390,36),(1300,70)]:
            ref.update(domain='example.com',width=width)
            ref['styles'][0]['size']=size
            record(s,'Chrome',Capture(**ref),'Computed CSS')
        md=render.markdown(s)
        self.assertIn('calc(',render.render(md))
        self.assertIn('CSS viewport bounds',md)
        self.assertIn(s['cards'][0]['id'],md)
        s['cards'][1]['keep']=False
        self.assertNotIn('calc(',render.spec(s)['fluid'])

    def test_accessible_action(self):
        s=initial()
        ref=json.loads((HERE/'sample.json').read_text())[1]
        ref['styles'][0].update(background='#ffffff',foreground='#eeeeee')
        record(s,'Chrome',Capture(**ref),'Computed CSS')
        self.assertGreaterEqual(render.spec(s)['actionContrast'],4.5)
        self.assertIn('normal text review',render.markdown(s))

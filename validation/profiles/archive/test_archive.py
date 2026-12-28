"""Only the invented window study and invented additional measurements."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import check_profiles as tool

BASE = Path(tool.report.__file__).resolve().parent / 'fictional'
ORIGINAL = (tool.HERE / 'fictional.csv').read_text(encoding='ascii')
OPTIONS = dict(days=['7','14'], endpoint='DARK_B', strengths=['0.1','1','10'],
               reference='1', qmin='1', qmax='1', error='0')


class Archive(unittest.TestCase):
    def read(self, profiles=ORIGINAL, *, edit=None, omit=(), **options):
        with TemporaryDirectory() as folder:
            local = Path(folder)
            for name in tool.report.SPEC:
                if name in omit:
                    continue
                text = (BASE / (name+'.csv')).read_text(encoding='ascii')
                if edit and name == edit[0]:
                    self.assertIn(edit[1], text)
                    text = text.replace(edit[1], edit[2])
                (local / (name+'.csv')).write_bytes(text.encode('ascii'))
            path = local / 'peaks.csv'
            path.write_bytes(profiles.encode('utf-8'))
            return tool.evaluate(local, path, **(OPTIONS | options))

    def test_scope_and_partition(self):
        data = self.read()
        a, b = data['all'], data['corroborated_fall']
        self.assertEqual((a['roster'], a['tested'], a['untested']), ([16,8], [4,3], [12,7]))
        self.assertEqual([a[k] for k in tool.TESTED], [[1,1]]*4)
        self.assertEqual(b['roster'], [4,4])
        self.assertEqual(b['other_scale_only'], b['tested'])
        self.assertEqual(b['tested'], [1,1])
        self.assertEqual(b['untested_reasons'], dict(mismatch=[1,1], quality=[1,1],
                                                     zero=[0,0], missing=[1,1]))
        for block in (a,b):
            self.assertEqual(block['tested'][0], sum(block[k][0] for k in tool.TESTED))
            self.assertEqual(block['untested'][0], sum(v[0] for v in block['untested_reasons'].values()))
            self.assertEqual(block['other_scale_directions'],
                             dict(all_below_one=[1,1], all_above_one=[0,0], both_directions=[0,0]))
            self.assertEqual(block['other_scale_only'][0],
                             sum(v[0] for v in block['other_scale_directions'].values()))
        for value in ['DARK_B','DEMO','T1R7','M1','S1R7']:
            self.assertNotIn(value, json.dumps(data))

    def test_row_order_and_exact_decimal_equality(self):
        header, *rows = ORIGINAL.splitlines()
        text = '\r\n'.join([header, *reversed(rows)])
        self.assertEqual(self.read(), self.read(text.replace(',100.0,', ',100.000000,')))
        result = self.read(text.replace(',100.0,', ',100.000001,'))['corroborated_fall']
        self.assertEqual(result['tested'], [0,0])
        self.assertEqual(result['untested_reasons']['mismatch'], [2,2])

    def test_unverified_profile_is_untested(self):
        for old, new, reason in [
            ('T1R7','Other','mismatch'), ('DARK_B','OTHER','mismatch'),
            ('0.1,50,good','0.1,50,poor','quality'),
            ('0.1,50,good','0.1,,unknown','quality'),
            ('0.1,50,good','0.1,0,good','zero')
        ]:
            with self.subTest(new=new):
                result = self.read(ORIGINAL.replace(old,new,1))['corroborated_fall']
                self.assertEqual(result['tested'], [0,0])
                self.assertEqual(result['untested_reasons'][reason][0], 1 + int(reason != 'zero'))

    def test_zero_blank_and_absent_are_not_positive_peaks(self):
        def availability(text):
            return self.read(text)['corroborated_fall']['level_status'][0]['earlier']
        self.assertEqual(availability(ORIGINAL), dict(missing=[3,3], zero=[0,0]))
        self.assertEqual(availability(ORIGINAL.replace('0.1,50,good','0.1,0,good',1)),
                         dict(missing=[3,3], zero=[1,1]))
        for text in [ORIGINAL.replace('0.1,50,good','0.1,,unknown',1),
                     '\n'.join(ORIGINAL.splitlines()[:1]+ORIGINAL.splitlines()[2:])]:
            self.assertEqual(availability(text), dict(missing=[4,4], zero=[0,0]))
        self.assertEqual(self.read(tool.HEADER+'\n')['all']['tested'], [0,0])

    def test_anchor_status(self):
        for replacement in ['80,poor','80,unknown','0,good']:
            result = self.read(edit=('erg','T1R14,DARK_B,80,good','T1R14,DARK_B,'+replacement))
            self.assertEqual(result['corroborated_fall']['tested'], [0,0])
        text = (BASE / 'erg.csv').read_text(encoding='ascii')
        rows = text.splitlines()
        full = rows[0]+',recordability\n' + ''.join(r+',measured\n' for r in rows[1:])
        self.assertEqual(self.read(edit=('erg',text,full)),self.read())
        for status in [',good,nonrecordable', ',unknown,unavailable']:
            other = full.replace('T1R14,DARK_B,80,good,measured', 'T1R14,DARK_B,'+status)
            result = self.read(edit=('erg',text,other))['corroborated_fall']
            self.assertEqual(result['tested'], [0,0])
            self.assertEqual(result['untested_reasons']['quality'], [2,2])

    def test_roster_kept_when_optional_window_files_absent(self):
        self.assertEqual(self.read(omit=('erg',))['all']['tested'], [0,0])
        self.assertEqual(self.read(omit=('views',))['corroborated_fall']['roster'], [0,0])
        self.assertEqual(self.read(omit=('views',))['all']['tested'], [4,3])

    def test_thresholds_and_review(self):
        for kwargs in [dict(v_drop=2), dict(s_rise=2),
                       dict(edit=('views','S1R14,central','S1R14,other')),
                       dict(edit=('views','S1R14,central,clear,none,yes',
                                          'S1R14,central,clear,none,no')),
                       dict(edit=('scores','S1R14,2,1,1,1,2','S1R14,2,1,1,1,5'))]:
            result = self.read(**kwargs)
            self.assertEqual(result['corroborated_fall']['tested'], [0,0])
            self.assertEqual(result['all']['tested'], [4,3])

    def test_grid_assumption_changes_feasibility(self):
        result = self.read(qmin='0.5',qmax='2')
        self.assertEqual(result['corroborated_fall']['fixed_possible'], [1,1])
        self.assertEqual(result['all']['fixed_possible'], [3,2])
        self.assertEqual(result['all']['order_failed'], [1,1])
        self.assertEqual(self.read(error='0.1')['all']['order_failed'], [0,0])

    def test_disconnected_scale_directions(self):
        # An extra fictional series, with the two reference values updated in
        # both sources. At 5% error the two closed gain intervals are
        # [209/420, 33/38] and [209/168, 30/19] if q ranges from 0.5 to 2.
        original_pair = ('DEMO,M1,R,7,T1R7,DARK_B,100,good\n'
                         'DEMO,M1,R,14,T1R14,DARK_B,80,good')
        pair = original_pair.replace(',100,', ',231,').replace(',80,', ',231,')
        lines = [tool.HEADER]
        for day, peaks in [('7', ['42','231','420']), ('14', ['57.75','231','330'])]:
            for s, peak in zip(OPTIONS['strengths'], peaks):
                lines.append(f'DEMO,M1,R,{day},T1R{day},DARK_B,{s},{peak},good')
        def read(lo, hi, error='0.05', text='\n'.join(lines)):
            return self.read(text, edit=('erg', original_pair, pair), qmin=lo, qmax=hi,
                             error=error)['corroborated_fall']
        for lo, hi, direction in [('0.5','2','both_directions'), ('1','2','all_below_one'),
                                  ('0.5','1','all_above_one')]:
            result = read(lo, hi)
            self.assertEqual(result['other_scale_only'], [1,1])
            self.assertEqual(result['fixed_possible'], [0,0])
            self.assertEqual(result['other_scale_directions'],
                             {d: [1,1] if d == direction else [0,0] for d in tool.DIRECTIONS})
        # The first closed interval reaches one exactly at 12% error.
        exact = read('0.5','2','0.12')
        self.assertEqual(exact['fixed_possible'], [1,1])
        self.assertEqual(exact['other_scale_only'], [0,0])
        self.assertEqual(read('0.5','2','0.119999')['fixed_possible'], [0,0])
        no_directions = {d: [0,0] for d in tool.DIRECTIONS}
        self.assertEqual(exact['other_scale_directions'], no_directions)
        for bad in ['\n'.join(lines[:-1]), '\n'.join(lines).replace('330,good', '330,poor'),
                    '\n'.join(lines).replace('330,good', '0,good'),
                    '\n'.join(lines).replace('231,good', '231.000001,good')]:
            result = read('0.5', '2', text=bad)
            self.assertEqual(result['tested'], [0,0])
            self.assertEqual(result['other_scale_directions'], no_directions)

    def test_direction_deduplicates_fellow_eyes(self):
        text = ORIGINAL.replace('0.1,45,good','0.1,40.5,good').replace('10,140,good','10,121.5,good')
        result = self.read(text)['all']
        self.assertEqual(result['other_scale_only'], [2,1])
        self.assertEqual(result['other_scale_directions']['all_below_one'], [2,1])

    def test_fatal_linkage_or_input_error(self):
        for old,new in [('T1R7','T1R14'), ('T1R7','T1L7'), ('T1R7','T5L7'),
                        ('M1,R,7','M1,R,8'), ('M1,R','M999,R'), ('DEMO','NEW'),
                        ('0.1,50','0.2,50'), ('0.1,50','1.0,50'), ('0.1,50','0.1,'),
                        ('0.1,50','0.1,+50'), ('study','Study'), ('DARK_B','DARK B'),
                        ('0.1,50','0.1,\u00b5')]:
            with self.subTest(new=new):
                with self.assertRaises(tool.report.Problem):
                    self.read(ORIGINAL.replace(old,new,1))
        with self.assertRaises(tool.report.Problem):
            self.read(edit=('scores','S1R7','S1L7'))

    def test_fatal_parameters(self):
        for kwargs in [dict(reference='5'), dict(error='1'), dict(error='.20'),
                       dict(qmin='0'), dict(qmax='0.5'), dict(v_drop=True), dict(s_rise=5),
                       dict(strengths=['1','1.0']), dict(strengths=['2','1']),
                       dict(strengths=['1']), dict(strengths=['0','1']),
                       dict(days=['14','7']), dict(endpoint='NONE')]:
            with self.assertRaises(tool.report.Problem):
                self.read(**kwargs)


if __name__ == '__main__':
    unittest.main()

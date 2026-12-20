import unittest
from story import check


def decision():
    return dict(action='act', sees='fallen bar', choice='stop', why='blocked', visible_cue='heels skid')


def scene():
    return dict(theme='society',question='Who can intervene?',ending_image='open hands',
                cast={'lead':'escape','crowd':'escape'},
                beats=[dict(enter=['lead','crowd'],image='crowd crosses',change='bar falls',
                            responses={'lead':decision(),'crowd':decision()}),
                       dict(image='locked bar',change='line halts',
                            responses={'lead':decision(),'crowd':decision()})])


class Story(unittest.TestCase):
    def test_complete_record(self):
        self.assertEqual(check(scene()), [])

    def test_unexplained_bystanders(self):
        d = scene()
        del d['beats'][1]['responses']['crowd']
        self.assertIn("beats[1].responses missing=['crowd'] extra=[]",check(d))
        for action in ['wait','leave']:
            d = scene()
            d['beats'][0]['responses']['crowd']['action'] = action
            self.assertIn('beats[0].crowd.why_not_help',check(d))

    def test_unseen_solution(self):
        d = scene()
        d['beats'][1]['uses'] = 'second-switch'
        self.assertIn('beats[1].uses',check(d))
        d['beats'][0]['sets_up'] = 'second-switch'
        self.assertEqual(check(d),[])

    def test_missing_evidence(self):
        d = scene()
        d['beats'][1]['responses']['lead']['visible_cue']='PASS'
        self.assertIn('beats[1].lead.visible_cue',check(d))

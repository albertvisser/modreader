"""unittests for ./readerapp/mmpreader.py
"""
import types
from readerapp import mmpreader as testee


class TestMMPFile:
    """unittests for mmpreader.MMPFile
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for mmpreader.MMPFile object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called MMPFile.__init__ with args', args)
        monkeypatch.setattr(testee.MMPFile, '__init__', mock_init)
        testobj = testee.MMPFile()
        assert capsys.readouterr().out == 'called MMPFile.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys):
        """unittest for MMPFile.__init__
        """
        def mock_get_xml(self):
            print('called MMPFile.get_xml_data')
            return 'root'
        def mock_get_track(self, *args):
            print('called MMPFile._get_track_data with args', args)
            return 'names', 'data', 'data_split'
        def mock_tracks2p(self, *args):
            print('called MMPFile._tracks_to_patterns with args', args)
            return 'patternstarts', 'patterndata'
        def mock_tracks2ps(self, *args):
            print('called MMPFile._tracks_to_patterns_split with args', args)
            return 'patternstarts_split', 'patterndata_split'
        def mock_get_bbtrack(self, *args):
            print('called MMPFile._get_bbtrack_data with args', args)
            return ['bb', 'names'], 'bbdata', 'bbdata_split'
        def mock_get_bbtrack_2(self, *args):
            print('called MMPFile._get_bbtrack_data with args', args)
            return [], 'bbdata', 'bbdata_split'
        def mock_bbtracks2p(self, *args):
            print('called MMPFile._bbtracks_to_patterns with args', args)
            return 'bbpatterndata'
        def mock_bbtracks2ps(self, *args):
            print('called MMPFile._bbtracks_to_patterns_split with args', args)
            return 'bbpatterndata_split'
        def mock_get_bbstarts(self, *args):
            print('called MMPFile._get_bbpatternstarts with args', args)
            return 'bbpatternstarts'
        monkeypatch.setattr(testee.MMPFile, '_get_xml_data', mock_get_xml)
        monkeypatch.setattr(testee.MMPFile, '_get_track_data', mock_get_track)
        monkeypatch.setattr(testee.MMPFile, '_tracks_to_patterns', mock_tracks2p)
        monkeypatch.setattr(testee.MMPFile, '_tracks_to_patterns_split', mock_tracks2ps)
        monkeypatch.setattr(testee.MMPFile, '_get_bbtrack_data', mock_get_bbtrack)
        monkeypatch.setattr(testee.MMPFile, '_bbtracks_to_patterns', mock_bbtracks2p)
        monkeypatch.setattr(testee.MMPFile, '_bbtracks_to_patterns_split', mock_bbtracks2ps)
        monkeypatch.setattr(testee.MMPFile, '_get_bbpatternstarts', mock_get_bbstarts)
        testobj = testee.MMPFile('filename')
        assert testobj.filename == 'filename'
        assert testobj.tracknames == 'names'
        assert testobj.patternstarts == 'patternstarts'
        assert testobj.patterndata == 'patterndata'
        assert testobj.patternstarts_split == 'patternstarts_split'
        assert testobj.patterndata_split == 'patterndata_split'
        assert testobj.bbtracknames == ['bb', 'names']
        assert testobj.bbpatterndata == 'bbpatterndata'
        assert testobj.bbpatterndata_split == 'bbpatterndata_split'
        assert testobj.bbpatternstarts == 'bbpatternstarts'
        assert testobj.nondrums == 'names'
        assert testobj.drums == ['bb (b)', 'names (n)']
        assert capsys.readouterr().out == (
                "called MMPFile.get_xml_data\n"
                "called MMPFile._get_track_data with args ('root',)\n"
                "called MMPFile._tracks_to_patterns with args ('data',)\n"
                "called MMPFile._tracks_to_patterns_split with args ('data_split',)\n"
                "called MMPFile._get_bbtrack_data with args ('root',)\n"
                "called MMPFile._bbtracks_to_patterns with args ('bbdata',)\n"
                "called MMPFile._bbtracks_to_patterns_split with args ('bbdata_split',)\n"
                "called MMPFile._get_bbpatternstarts with args ('root',)\n")
        monkeypatch.setattr(testee.MMPFile, '_get_bbtrack_data', mock_get_bbtrack_2)
        testobj = testee.MMPFile('filename')
        assert testobj.filename == 'filename'
        assert testobj.tracknames == 'names'
        assert testobj.patternstarts == 'patternstarts'
        assert testobj.patterndata == 'patterndata'
        assert testobj.patternstarts_split == 'patternstarts_split'
        assert testobj.patterndata_split == 'patterndata_split'
        assert testobj.bbtracknames == []
        assert testobj.bbpatterndata == 'bbpatterndata'
        assert testobj.bbpatterndata_split == 'bbpatterndata_split'
        assert testobj.bbpatternstarts == 'bbpatternstarts'
        assert testobj.nondrums == 'names'
        assert testobj.drums == []
        assert capsys.readouterr().out == (
                "called MMPFile.get_xml_data\n"
                "called MMPFile._get_track_data with args ('root',)\n"
                "called MMPFile._tracks_to_patterns with args ('data',)\n"
                "called MMPFile._tracks_to_patterns_split with args ('data_split',)\n"
                "called MMPFile._get_bbtrack_data with args ('root',)\n"
                "called MMPFile._bbtracks_to_patterns with args ('bbdata',)\n"
                "called MMPFile._bbtracks_to_patterns_split with args ('bbdata_split',)\n"
                "called MMPFile._get_bbpatternstarts with args ('root',)\n")

    def test_get_xml_data(self, monkeypatch, capsys):
        """unittest for MMPFile.get_xml_data
        """
        def mock_stat(self, *args):
            print(f"called path('{self}').stat")
            return types.SimpleNamespace(st_mtime=999)
        def mock_stat_2(self, *args):
            nonlocal counter
            print(f"called path('{self}').stat")
            counter += 1
            if counter > 1:
                raise FileNotFoundError
            return types.SimpleNamespace(st_mtime=999)
        def mock_run(*args, **kwargs):
            print('called subprocess.run with args', args, kwargs)
        class MockET:
            def __init__(self, *args, **kwargs):
                print('called et.ElementTree with args', args, kwargs)
            def getroot(self):
                print('called et.ElementTree.getroot')
                return 'root'
        monkeypatch.setattr(testee.pathlib.Path, 'stat', mock_stat)
        monkeypatch.setattr(testee.subprocess, 'run', mock_run)
        monkeypatch.setattr(testee.et, 'ElementTree', MockET)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.filename = 'filename'
        assert testobj._get_xml_data() == "root"
        assert capsys.readouterr().out == (
                "called path('filename').stat\n"
                "called path('/tmp/filename.mmp').stat\n"
                "called et.ElementTree with args () {'file': '/tmp/filename.mmp'}\n"
                "called et.ElementTree.getroot\n")
        counter = 0
        monkeypatch.setattr(testee.pathlib.Path, 'stat', mock_stat_2)
        assert testobj._get_xml_data() == "root"
        assert capsys.readouterr().out == (
                "called path('filename').stat\n"
                "called path('/tmp/filename.mmp').stat\n"
                "called subprocess.run with args (['lmms', 'dump', 'filename'],)"
                " {'stdout': <_io.TextIOWrapper name='/tmp/filename.mmp' mode='w' encoding='UTF-8'>,"
                " 'check': False}\n"
                "called et.ElementTree with args () {'file': '/tmp/filename.mmp'}\n"
                "called et.ElementTree.getroot\n")

    def test_get_track_data(self, monkeypatch, capsys):
        """unittest for MMPFile.get_track_data
        """
        class Element:
            def __init__(self, number):
                self.data = {'name': f'name{number}'}
            def get(self, arg):
                print(f'called element.get with arg {arg}')
                return self.data[arg]
        def mock_find(*args):
            print('called element.findall with args', args)
            return []
        def mock_find_2(*args):
            print('called element.findall with args', args)
            return element1, element2
        def mock_read(*args):
            print('called MMPFile._read_track with args', args)
            return ['data'], ['data_split']
        root = types.SimpleNamespace(findall=mock_find)
        element1 = Element(1)
        element2 = Element(2)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._read_track = mock_read
        assert testobj._get_track_data(root) == (set(), {}, {})
        assert capsys.readouterr().out == (
                "called element.findall with args ('./song/trackcontainer/track[@type=\"0\"]',)\n")
        root.findall = mock_find_2
        assert testobj._get_track_data(root) == ({'name1', 'name2'},
                                                 {'name1': ['data'], 'name2': ['data']},
                                                 {'name1': ['data_split'], 'name2': ['data_split']})
        assert capsys.readouterr().out == (
                "called element.findall with args ('./song/trackcontainer/track[@type=\"0\"]',)\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                f"called MMPFile._read_track with args ({element1},)\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                f"called MMPFile._read_track with args ({element2},)\n")

    def test_tracks_to_patterns(self, monkeypatch, capsys):
        """unittest for MMPFile.tracks_to_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        trackdata = {}
        assert testobj._tracks_to_patterns(trackdata) == ({}, {})
        assert capsys.readouterr().out == ""
        trackdata = {'xxx': [(2, 'pattern2',), (1, 'pattern1',)]}
        assert testobj._tracks_to_patterns(trackdata) == ({'xxx': [1, 2]},
                                                          {'xxx': [(1, 'pattern1'),
                                                                   (2, 'pattern2')]})
        assert capsys.readouterr().out == ""

    def test_tracks_to_patterns_split(self, monkeypatch, capsys):
        """unittest for MMPFile.tracks_to_patterns_split
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        trackdata_split = {}
        assert testobj._tracks_to_patterns_split(trackdata_split) == ({}, {})
        assert capsys.readouterr().out == ("")
        trackdata_split = {'xxx': [(2, 'pattern', 'pattlen'), (1, 'pattern', 'pattlen'),
                                   (3, 'pattern2', 'pattlen2')]}
        assert testobj._tracks_to_patterns_split(trackdata_split) == (
                {'xxx': [-1, 1, 1, 2]},
                {'xxx': [('pattern', 'pattlen'), ('pattern2', 'pattlen2')]})
        assert capsys.readouterr().out == ("")

    def test_get_bbtrack_data(self, monkeypatch, capsys):
        """unittest for MMPFile.get_bbtrack_data
        """
        class Element:
            def __init__(self, number):
                self.data = {'name': f'name{number}'}
            def get(self, arg):
                print(f'called element.get with arg {arg}')
                return self.data[arg]
        def mock_find(*args):
            print('called element.findall with args', args)
            return []
        def mock_find_2(*args):
            print('called element.findall with args', args)
            return element1, element2
        def mock_read(*args, **kwargs):
            print('called MMPFile._read_track with args', args, kwargs)
            return ([(1, 'pattdata', 'len'), (2, 'pattdata2', 'len2'), (3, '', '')],
                    [(0, 'pattdata', 'len'), (1, 'pattdata2', 'len2'), (2, '', '')])
        root = types.SimpleNamespace(findall=mock_find)
        element1 = Element(1)
        element2 = Element(2)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._read_track = mock_read
        assert testobj._get_bbtrack_data(root) == ([], {}, {})
        assert capsys.readouterr().out == (
                "called element.findall with args ('.//bbtrack/trackcontainer/track',)\n")
        root.findall = mock_find_2
        # breakpoint()
        assert testobj._get_bbtrack_data(root) == (
                ['name1', 'name2'],
                {1: {'name1': 'pattdata', 'name2': 'pattdata'},
                 2: {'name1': 'pattdata2', 'name2': 'pattdata2'}},
                {'name1': [[(0, 'pattdata'), (1, 'pattdata2'), (2, '')]],
                 'name2': [[(0, 'pattdata'), (1, 'pattdata2'), (2, '')]]})
        assert capsys.readouterr().out == (
                "called element.findall with args ('.//bbtrack/trackcontainer/track',)\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                f"called MMPFile._read_track with args ({element1},) {{'bbtrack': True}}\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                "called element.get with arg name\n"
                f"called MMPFile._read_track with args ({element2},) {{'bbtrack': True}}\n")

    def test_bbtracks_to_patterns(self, monkeypatch, capsys):
        """unittest for MMPFile.bbtracks_to_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        bbtrackdata = {}
        bbtracklen = {}
        assert testobj._bbtracks_to_patterns(bbtrackdata) == {}
        assert capsys.readouterr().out == ""
        bbtrackdata = {0: 'pattdata', 1: 'pattdata2'}
        bbtracklen = {0: [1, 2, 4, 2], 1: [2, 1, 2, 1]}
        assert testobj._bbtracks_to_patterns(bbtrackdata) == {0: ('pattdata',), 1: ('pattdata2',)}
        assert capsys.readouterr().out == ""

    def test_bbtracks_to_patterns_split(self, monkeypatch, capsys):
        """unittest for MMPFile.bbtracks_to_patterns_split
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        bbtrackdata_split = {}
        assert testobj._bbtracks_to_patterns_split(bbtrackdata_split) == {}
        assert capsys.readouterr().out == ""
        bbtrackdata_split = {'xxx': [[(1, 2), (2, 3)]], 'yyy': [[(1, 0), (2, 2)]]}
        assert testobj._bbtracks_to_patterns_split(bbtrackdata_split) == {
                1: [('xxx', 2)], 2: [('xxx', 3), ('yyy', 2)]}
        assert capsys.readouterr().out == ""

    def test_get_bbpatternstarts(self, monkeypatch, capsys):
        """unittest for MMPFile.get_bbpatternstarts
        """
        class Element:
            def __init__(self, number):
                self._number = number
                self.data = {'pos': number, 'len': 4}
            def get(self, arg):
                print(f'called element.get with arg {arg}')
                return self.data[arg]
            def findall(self, arg):
                print(f'called element.findall with arg {arg}')
                return Element(10 * self._number + 1), Element(10 * self._number + 2)
        def mock_find(*args):
            print('called element.findall with args', args)
            return []
        def mock_find_2(*args):
            print('called element.findall with args', args)
            return element1, element2
        root = types.SimpleNamespace(findall=mock_find)
        element1 = Element(1)
        element2 = Element(2)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._get_bbpatternstarts(root) == []
        assert capsys.readouterr().out == (
                "called element.findall with args ('./song/trackcontainer/track[@type=\"1\"]',)\n")
        root.findall = mock_find_2
        assert testobj._get_bbpatternstarts(root) == [(11, 1, 4), (12, 1, 4), (21, 2, 4), (22, 2, 4)]
        assert capsys.readouterr().out == (
                "called element.findall with args ('./song/trackcontainer/track[@type=\"1\"]',)\n"
                "called element.findall with arg bbtco\n"
                "called element.get with arg pos\n"
                "called element.get with arg len\n"
                "called element.get with arg pos\n"
                "called element.get with arg len\n"
                "called element.findall with arg bbtco\n"
                "called element.get with arg pos\n"
                "called element.get with arg len\n"
                "called element.get with arg pos\n"
                "called element.get with arg len\n")

    def test_read_track(self, monkeypatch, capsys):
        """unittest for MMPFile._read_track
        """
        class Element:
            def __init__(self, number):
                self._number = number
            def get(self, arg, default=0):
                print(f'called element.get with arg {arg}')
                if arg == 'pos':
                    return 10 * self._number + 2
                if arg == 'len':
                    return self._number
                if arg == 'key':
                    return 10 + self._number
                return default
            def findall(self, arg):
                print(f"called element.findall with arg '{arg}'")
                if arg == 'pattern':
                    return Element(1), Element(2)
                if arg == 'note':
                    count = self._number * 10
                    return Element(count), Element(count + 1)
        def mock_find(arg):
            print(f"called element.findall with arg '{arg}'")
            return []
        monkeypatch.setattr(testee.shared, 'timing_unit', 2)
        monkeypatch.setattr(testee.shared, 'time_unit', 8)
        monkeypatch.setattr(testee.shared, 'per_line', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)
        track = types.SimpleNamespace(findall=mock_find)
        assert testobj._read_track(track) == ([], [])
        assert capsys.readouterr().out == "called element.findall with arg 'pattern'\n"
        track = Element(0)
        assert testobj._read_track(track) == ([(12, [(20, 102), (21, 112)]),
                                               (22, [(30, 202), (31, 212)])],
                                              [(1, [], 4), (2, [(20, 47)], 4), (3, [(21, 48)], 61),
                                               (2, [], 4), (3, [(30, 97)], 4), (4, [(31, 98)], 116)])
        assert capsys.readouterr().out == ("called element.findall with arg 'pattern'\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg len\n"
                                           "called element.findall with arg 'note'\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg len\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg len\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg len\n"
                                           "called element.findall with arg 'note'\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg len\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg key\n"
                                           "called element.get with arg pos\n"
                                           "called element.get with arg len\n")
        # 187-188
        # 197->203 pattern opknippen

    def test_process(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.process
        """
        class MockApp:
            "stub"
            def __init__(self):
                "drum samples en de manier waarop ze moeten wordden weergegeven"
                self.list_samples = 'list_samples'
                self.assigned = (['xxx', 'yyy', 'xxx+yyy', 'zzz'],
                                 ['x', 'y', 'xy', 'z'], 'xyz')
                # self.mark_samples = 'mark_samples'
            def list_items(self, *args):
                "wordt alleen aangeroepen voor de linker listbox -> instrument samples"
                return ['aaa', 'bbb'] if args[0] == 'list_samples' else ['Drums (*)']
            def get_general_filename(self):
                print('called ReaderApp.get_general_filename')
                return str(tmp_path / 'genfile')
            def get_drums_filename(self):
                print('called ReaderApp.get_drums_filename')
                return str(tmp_path / 'drumsfile')
            def get_instrument_filename(self, name):
                print(f"called ReaderApp.get_instrument_filename with arg '{name}'")
                return str(tmp_path / f'{name}file')
        def mock_print_prep_inst(*args):
            print('called RppFile.prepare_print_instruments with args', args)
        def mock_print_prep_bb(*args):
            print('called RppFile.prepare_print_beat_bassline with args', args)
        def mock_print_gen(*args, **kwargs):
            print('called RppFile.print_general_data with args', args, kwargs)
        def mock_print_inst(*args, **kwargs):
            print('called RppFile.print_instrument with args', args, kwargs)
        def mock_print_drums(*args, **kwargs):
            print('called RppFile.print_drums with args', args, kwargs)
        def mock_print_bb(*args, **kwargs):
            print('called RppFile.print_beat_bassline with args', args, kwargs)
        def mock_print_drumtrack(*args, **kwargs):
            print('called RppFile.print_drumtrack with args', args, kwargs)
            return ['xxx']
        def mock_print_inst_full(*args, **kwargs):
            print('called RppFile.print_instrument_full with args', args, kwargs)
        def mock_print_drumtrack_full(*args, **kwargs):
            print('called RppFile.print_drumtrack_full with args', args, kwargs)
        def mock_print_bb_full(*args, **kwargs):
            print('called RppFile.print_bb_full with args', args, kwargs)
        def mock_print_all_full(*args, **kwargs):
            print('called RppFile.print_all_instruments_full with args', args, kwargs)
        testobj = self.setup_testobj(monkeypatch, capsys)
        # testobj.instruments = {1: 'aaa', 2: 'bbb', 3: 'Drums'}
        testobj.bbtracknames = []
        testobj.prepare_print_instruments = mock_print_prep_inst
        testobj.prepare_print_beat_bassline = mock_print_prep_bb
        testobj.print_general_data = mock_print_gen
        testobj.print_instrument = mock_print_inst
        testobj.print_drums = mock_print_drums
        testobj.print_drumtrack = mock_print_drumtrack
        testobj.print_beat_bassline = mock_print_bb
        testobj.print_instrument_full = mock_print_inst_full
        testobj.print_drumtrack_full = mock_print_drumtrack_full
        testobj.print_beat_bassline_full = mock_print_bb_full
        testobj.print_all_instruments_full = mock_print_all_full
        mainapp = MockApp()
        options = {'continuous': False, 'single_file': True}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ([],)\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args ([], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_all_instruments_full with args"
                # " (['aaa', 'bbb', 'Drums'], {'continuous': False, 'single_file': True},"
                " (['aaa', 'bbb'], 'xyz', {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        options = {'continuous': True, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ([],)\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args ([], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called RppFile.print_drums with args"
                " ([('xxx', 'x'), ('yyy', 'y'), ('xxx+yyy', 'xy'), ('zzz', 'z')], 'xyz',"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument_full with args"
                " ('aaa', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument_full with args"
                " ('bbb', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>}\n")
                # "called ReaderApp.get_instrument_filename with arg 'Drums'\n"
                # "called RppFile.print_instrument_full with args"
                # " (3, {'continuous': True, 'single_file': False},"
                # f" <_io.TextIOWrapper name='{tmp_path}/Drumsfile'"
                # " mode='w' encoding='UTF-8'>)\n")
        options = {'continuous': False, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ([],)\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args ([], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called RppFile.print_drums with args"
                " ([('xxx', 'x'), ('yyy', 'y'), ('xxx+yyy', 'xy'), ('zzz', 'z')], 'xyz',"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument with args"
                f" ('aaa', <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>) {}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument with args"
                f" ('bbb', <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>) {}\n")
                # "called ReaderApp.get_instrument_filename with arg 'Drums'\n"
                # "called RppFile.print_instrument with args"
                # f" (3, <_io.TextIOWrapper name='{tmp_path}/Drumsfile'"
                # " mode='w' encoding='UTF-8'>)\n")
        mainapp.assigned = (['xxx', 'yyy'], ['x', 'y'], 'xy')
        testobj.bbtracknames = ['xxx', 'yyy']
        options = {'continuous': False, 'single_file': True}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ([],)\n"
                "called RppFile.prepare_print_beat_bassline with args"
                " ([('xxx', 'x'), ('yyy', 'y')], 'xy')\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args ([], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_all_instruments_full with args"
                # " (['aaa', 'bbb', 'Drums'], {'continuous': False, 'single_file': True},"
                " (['aaa', 'bbb'], 'xy', {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        options = {'continuous': True, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ([],)\n"
                "called RppFile.prepare_print_beat_bassline with args"
                " ([('xxx', 'x'), ('yyy', 'y')], 'xy')\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args ([], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbdrums'\n"
                "called RppFile.print_bb_full with args"
                " ('xy', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/bbdrumsfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument_full with args"
                " ('aaa', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument_full with args"
                " ('bbb', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>}\n")
        options = {'continuous': False, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ([],)\n"
                "called RppFile.prepare_print_beat_bassline with args"
                " ([('xxx', 'x'), ('yyy', 'y')], 'xy')\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args ([], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbdrums'\n"
                "called RppFile.print_beat_bassline with args"
                " ([('xxx', 'x'), ('yyy', 'y')], 'xy')"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/bbdrumsfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument with args"
                f" ('aaa', <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>) {}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument with args"
                f" ('bbb', <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>) {}\n")

        mainapp.assigned = (['drums'], ['*'], '*')
        testobj.bbtracknames = []
        options = {'continuous': False, 'single_file': True}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args (['drums'],)\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args (['drums'], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_all_instruments_full with args"
                " (['aaa', 'bbb'], '*', {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        options = {'continuous': True, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args (['drums'],)\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args (['drums'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'drums'\n"
                "called RppFile.print_instrument_full with args"
                " ('drums', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/drumsfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument_full with args"
                " ('aaa', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument_full with args"
                " ('bbb', {'continuous': True, 'single_file': False})"
                f" {{'_out': <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>}\n")
        options = {'continuous': False, 'single_file': False}
        assert testobj.process(mainapp, options) == ['track drums: xxx']
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args (['drums'],)\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args (['drums'], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'drums'\n"
                "called RppFile.print_drumtrack with args"
                f" ('drums',) {{'_out': <_io.TextIOWrapper name='{tmp_path}/drumsfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument with args"
                f" ('aaa', <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>) {}\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument with args"
                f" ('bbb', <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>) {}\n")

    def test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for MMPFile.prepare_print_instruments
        """
        def mock_inst(*args):
            print('called shared.get_inst_name with args', args)
            return 'instname'
        def mock_note(*args):
            print('called shared.get_note_name with args', args)
            return 'notename'
        monkeypatch.setattr(testee.shared, 'get_inst_name', mock_inst)
        monkeypatch.setattr(testee.shared, 'get_note_name', mock_note)
        monkeypatch.setattr(testee.shared, 'timing_unit', 4)
        monkeypatch.setattr(testee.shared, 'note2drums', 10)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.tracknames = []
        testobj.patterndata = {}
        testobj.prepare_print_instruments()
        assert testobj.druminst == []
        assert testobj.notes_data_dict == {}
        assert testobj.all_notes == {}
        assert testobj.total_length == 0
        assert capsys.readouterr().out == ("")
        testobj.prepare_print_instruments(druminst=['xxx'])
        assert testobj.druminst == ['xxx']
        assert testobj.notes_data_dict == {}
        assert testobj.all_notes == {}
        assert testobj.total_length == 0
        capsys.readouterr().out == ""
        testobj.tracknames = ['xxx', 'yyy']
        testobj.patterndata = {'xxx': [(0, [(1, 0)]), (4, [(1, 0), (1, 4)])],
                               'yyy': [(0, [(2, 0)]), (4, [(2, 0), (3, 8)])]}
        testobj.prepare_print_instruments()
        assert testobj.druminst == []
        assert testobj.notes_data_dict == {'xxx': {1: ['notename', 'notename', 'notename']},
                                           'yyy': {2: ['notename', 'notename', '...', '...'],
                                                   3: ['...', '...', '...', 'notename']}}
        assert testobj.all_notes == {'xxx': {1}, 'yyy': {2, 3}}
        assert testobj.total_length == 4
        assert capsys.readouterr().out == ("called shared.get_note_name with args (13,)\n"
                                           "called shared.get_note_name with args (13,)\n"
                                           "called shared.get_note_name with args (13,)\n"
                                           "called shared.get_note_name with args (14,)\n"
                                           "called shared.get_note_name with args (14,)\n"
                                           "called shared.get_note_name with args (15,)\n")
        testobj.prepare_print_instruments(druminst=['xxx'])
        assert testobj.druminst == ['xxx']
        assert testobj.notes_data_dict == {'xxx': {1: ['instname', 'instname', 'instname']},
                                           'yyy': {2: ['notename', 'notename', '...', '...'],
                                                   3: ['...', '...', '...', 'notename']}}
        assert testobj.all_notes == {'xxx': {1}, 'yyy': {2, 3}}
        assert testobj.total_length == 4
        assert capsys.readouterr().out == ("called shared.get_inst_name with args (23,)\n"
                                           "called shared.get_inst_name with args (23,)\n"
                                           "called shared.get_inst_name with args (23,)\n"
                                           "called shared.get_note_name with args (14,)\n"
                                           "called shared.get_note_name with args (14,)\n"
                                           "called shared.get_note_name with args (15,)\n")

    # niet geïmplementeerde methode
    def _test_prepare_print_drums(self, monkeypatch, capsys):
        """unittest for MMPFile.prepare_print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.prepare_print_drums(sample_list) == "expected_result"
        assert capsys.readouterr().out == ("")

    def test_prepare_print_beat_bassline(self, monkeypatch, capsys):
        """unittest for MMPFile.prepare_print_beat_bassline
        """
        monkeypatch.setattr(testee.shared, 'timing_unit', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.bbpatternstarts = [(0, 0, 0), (0, 1, 0)]
        testobj.bbpatterndata = {0: [''], 1: ['']}
        testobj.bbtracknames = []
        testobj.notes_data_dict = {}
        testobj.prepare_print_beat_bassline([], '')
        assert testobj.total_bblength == 0
        assert testobj.notes_data_dict == {}
        assert capsys.readouterr().out == ""
        testobj.notes_data_dict['bb'] = {}
        testobj.prepare_print_beat_bassline([('sam', 'ple'), ('lis', 't')], 'xy')
        assert testobj.total_bblength == 0
        assert testobj.notes_data_dict['bb'] == {'x': [], 'y': []}
        assert capsys.readouterr().out == ""
        testobj.bbpatternstarts = [(0, 0, 16), (16, 1, 16)]
        testobj.bbpatterndata = {0: [{}], 1: [{}]}
        testobj.bbtracknames = ['x', 'y']
        testobj.notes_data_dict['bb'] = {}
        testobj.prepare_print_beat_bassline([('x', 1), ('y', 0)], 'xy')
        assert testobj.total_bblength == 8
        assert testobj.notes_data_dict['bb'] == {'x': ['.', '.', '.', '.', '.', '.', '.', '.'],
                                                 'y': ['.', '.', '.', '.', '.', '.', '.', '.']}
        assert capsys.readouterr().out == ""
        testobj.bbpatterndata = {0: [{'x': [], 'y': []}], 1: [{'x': [], 'y': []}]}
        testobj.notes_data_dict['bb'] = {}
        testobj.prepare_print_beat_bassline([('x', 1), ('y', 0)], 'xy')
        assert testobj.total_bblength == 8
        assert testobj.notes_data_dict['bb'] == {'x': ['.', '.', '.', '.', '.', '.', '.', '.'],
                                                 'y': ['.', '.', '.', '.', '.', '.', '.', '.']}
        assert capsys.readouterr().out == ""
        testobj.bbtracknames = ['xxx', 'yyy']
        testobj.bbpatterndata = {0: [{'xxx': [(0, 0), (0, 4)], 'yyy': [(0, 8)]}],
                                 1: [{'xxx': [(0, 4)], 'yyy': [(0, 12)]}]}
        testobj.notes_data_dict['bb'] = {}
        testobj.prepare_print_beat_bassline([('xxx', 'x'), ('yyy', 'y')], 'xy')
        assert testobj.total_bblength == 8
        assert testobj.notes_data_dict['bb'] == {'x': ['x', 'x', '.', '.', '.', 'x', '.', '.'],
                                                 'y': ['.', '.', 'y', '.', '.', '.', '.', 'y']}
        assert capsys.readouterr().out == ""

    def test_print_general_data(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_general_data
        """
        # testobj.print_general_data([('x', 1), ('y', 0)], False, _out=sys.stdout)
        # 321-346
        """unittest for RppFile.print_general_data
        """
        def mock_build_header(*args):
            print("called shared.build_header with args", args)
            return ['header']
        def mock_build_inst_list(*args):
            print("called shared.build_inst_list with args", args)
            return ['inst', 'list']
        def mock_build_patt_header(*args):
            print("called shared.build_patt_header with args", args)
            return ['patt_header']
        def mock_build_patt_list(*args):
            print("called shared.build_patt_list with args", args)
            return ['patt', 'list']
        monkeypatch.setattr(testee.shared, 'build_header', mock_build_header)
        monkeypatch.setattr(testee.shared, 'build_inst_list', mock_build_inst_list)
        monkeypatch.setattr(testee.shared, 'build_patt_header', mock_build_patt_list)
        monkeypatch.setattr(testee.shared, 'build_patt_list', mock_build_patt_list)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.filename = 'testfile'
        testobj.tracknames = []
        testobj.patternstarts_split = {}
        testobj.bbtracknames = []
        testobj.bbpatternstarts = []
        testobj.print_general_data(full=True)
        # redirected print output is unfortunately not captured
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([],)\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_general_data(_out=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([],)\n"
                "called shared.build_patt_list with args ()\n")
        testobj.tracknames = ['xxx', 'yyy']
        testobj.patternstarts_split = {'xxx': 1, 'yyy': 2}
        # testobj.pattern_list = {1: [(0, 0), (1, 1), (3, 1)], 2: [(0, 0), (1, 0)]}
        testobj.bbtracknames = ['yyy']
        with outfile.open('w') as out:
            testobj.print_general_data(_out=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\npatt\nlist\npatt\nlist\n"
                                       "inst\nlist\npatt\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([(1, 'xxx'), (2, 'yyy')],)\n"
                "called shared.build_patt_list with args ()\n"  # waarom 1x leeg er tussen?
                "called shared.build_patt_list with args (1, 'xxx', 1)\n"
                "called shared.build_patt_list with args (2, 'yyy', 2)\n"
                "called shared.build_inst_list with args"
                " ([(1, 'yyy ')], 'Beat/Bassline instruments:')\n"
                "called shared.build_patt_list with args ('Beat/Bassline patterns:',)\n"
                "called shared.build_patt_list with args ('', '', [])\n")
        with outfile.open('w') as out:
            testobj.print_general_data([('xxx', 'x'), ('yyy', 'y')], True, _out=out)
        assert outfile.read_text() == ("header\ninst\nlist\ninst\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([(1, 'xxx'), (2, 'yyy')],)\n"
                "called shared.build_inst_list with args"
                " ([(1, 'yyy (y)')], 'Beat/Bassline instruments:')\n")
        with outfile.open('w') as out:
            testobj.print_general_data([('xxx', 'x'), ('yyy', 'y')], _out=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\npatt\nlist\npatt\nlist\n"
                                       "inst\nlist\npatt\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([(1, 'xxx'), (2, 'yyy')],)\n"
                "called shared.build_patt_list with args ()\n"  # waarom 1x leeg er tussen?
                "called shared.build_patt_list with args (1, 'xxx', 1)\n"
                "called shared.build_patt_list with args (2, 'yyy', 2)\n"
                "called shared.build_inst_list with args"
                " ([(1, 'yyy (y)')], 'Beat/Bassline instruments:')\n"
                "called shared.build_patt_list with args ('Beat/Bassline patterns:',)\n"
                "called shared.build_patt_list with args ('', '', [])\n")
        with outfile.open('w') as out:
            testobj.print_general_data([('xxx', 'x'), ('zzz', 'z')], _out=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\npatt\nlist\npatt\nlist\n"
                                       "inst\nlist\npatt\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([(1, 'xxx'), (2, 'yyy')],)\n"
                "called shared.build_patt_list with args ()\n"  # waarom 1x leeg er tussen?
                "called shared.build_patt_list with args (1, 'xxx', 1)\n"
                "called shared.build_patt_list with args (2, 'yyy', 2)\n"
                "called shared.build_inst_list with args"
                " ([(1, 'yyy ')], 'Beat/Bassline instruments:')\n"
                "called shared.build_patt_list with args ('Beat/Bassline patterns:',)\n"
                "called shared.build_patt_list with args ('', '', [])\n")

    def test_print_instrument(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_instrument
        """
        def mock_note(*args):
            print('called shared.get_note_name with args', args)
            return f'N{args[0]:2}'
        monkeypatch.setattr(testee.shared, 'get_note_name', mock_note)
        # shared.octve_length is 12
        # 356-376
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.patterndata_split = {'xxx': []}
        testobj.print_instrument('xxx')
        assert capsys.readouterr().out == ""  # print redirection komt hier niet in terecht
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_instrument('xxx', _out=out)
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ""
        # 357-376
        testobj.patterndata_split = {'xxx': [([], 0)]}
        with outfile.open('w') as out:
            testobj.print_instrument('xxx', _out=out)
        assert outfile.read_text() == "pattern  1:\n\n"
        assert capsys.readouterr().out == ("")
        # 362-363, 365-375
        testobj.patterndata_split = {'xxx': [([(1, 0), (2, 1), (1, 3)], 4)]}
        with outfile.open('w') as out:
            testobj.print_instrument('xxx', _out=out)
        assert outfile.read_text() == ("pattern  1:\n"
                                       "            ... N14 ... ...\n"
                                       "            N13 ... ... N13\n\n")
        assert capsys.readouterr().out == ("called shared.get_note_name with args (14,)\n"
                                           "called shared.get_note_name with args (13,)\n"
                                           "called shared.get_note_name with args (13,)\n")
        # 374->364  empty pattern?

    def test_print_beat_bassline(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_beat_bassline
        """
        def mock_determine(*args):
            print('called MMPFile._determine_bbplattern_length with args', args)
            return 48  # 4 * 12
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.bbpatterndata_split = {}
        testobj._determine_bbpattern_length = mock_determine
        testobj.print_beat_bassline([], '')
        assert capsys.readouterr().out == ("")
        testobj.bbpatterndata_split = {1: []}
        testobj.print_beat_bassline([], '')
        assert capsys.readouterr().out == (  # print redirection komt hier niet in terecht
                "called MMPFile._determine_bbplattern_length with args (2,)\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_beat_bassline([], '', _out=out)
        assert outfile.read_text() == "pattern  2:\n\n"
        assert capsys.readouterr().out == (
                "called MMPFile._determine_bbplattern_length with args (2,)\n")
        testobj.bbpatterndata_split = {1: [('qqq', [])]}
        with outfile.open('w') as out:
            testobj.print_beat_bassline([], 'xy', _out=out)
        assert outfile.read_text() == "pattern  2:\n\n"
        assert capsys.readouterr().out == (
                "called MMPFile._determine_bbplattern_length with args (2,)\n")
        testobj.bbpatterndata_split = {1: [('yyy', [('y', 1)])]}
        with outfile.open('w') as out:
            testobj.print_beat_bassline([('xxx', 'x'), ('yyy', 'y')], 'xy', _out=out)
        assert outfile.read_text() == "pattern  2:\n            .y..\n\n"
        assert capsys.readouterr().out == (
                "called MMPFile._determine_bbplattern_length with args (2,)\n")

    def test_print_drumtrack(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_drumtrack
        """
        def mock_inst(*args):
            print('called shared.get_inst_name with args', args)
            return str(args[0])
        monkeypatch.setattr(testee.shared, 'get_inst_name', mock_inst)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.patterndata_split = {'xxx': []}
        # 414-441
        assert testobj.print_drumtrack('xxx') == set()
        assert capsys.readouterr().out == ("")  # print redirection komt hier niet in terecht
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            assert testobj.print_drumtrack('xxx', _out=out) == set()
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ("")
        # 417-440
        testobj.patterndata_split = {'xxx': [([], 0)]}
        with outfile.open('w') as out:
            assert testobj.print_drumtrack('xxx', _out=out) == set()
        assert outfile.read_text() == "pattern  1:\n\n"
        assert capsys.readouterr().out == ("")
        # 421-428, 433-437, 439
        testobj.patterndata_split = {'xxx': [([(24, 0), (25, 1), (24, 3)], 4)]}
        with outfile.open('w') as out:
            assert testobj.print_drumtrack('xxx', _out=out) == set()
        assert outfile.read_text() == "pattern  1:\n\n"
        assert capsys.readouterr().out == ("called shared.get_inst_name with args (1,)\n"
                                           "called shared.get_inst_name with args (2,)\n"
                                           "called shared.get_inst_name with args (1,)\n")
        # 424       notestr == '?'
        # 426       notestr == ''
        # 434-435   x in events[letter]
        # 439       empty pattern?

    # niet geïmplementeerde methode
    def _test_print_drums(self, monkeypatch, capsys):
        """unittest for MMPFile.print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_drums(sample_list, printseq, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def test_determine_bbpattern_length(self, monkeypatch, capsys):
        """unittest for MMPFile._determine_bbpattern_length
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.bbpatternstarts = [(0, 1, 4), (4, 3, 8)]
        assert testobj._determine_bbpattern_length(1) == 4
        assert testobj._determine_bbpattern_length(2) == 0
        assert testobj._determine_bbpattern_length(3) == 8

    def test_print_instrument_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_instrument_full
        """
        def mock_get(arg):
            print(f'called get_druminst_order with arg {arg}')
            return arg
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        monkeypatch.setattr(testee, 'get_druminst_order', mock_get)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.druminst = []
        testobj.all_notes = {'xxx': set(), 'yyy': set()}
        testobj.total_length = 0
        testobj.notes_data_dict = {}
        opts = {'max_events': 4, 'crop_empty': True}
        testobj.print_instrument_full('xxx', opts)
        assert capsys.readouterr().out == ("")  # print redirection komt hier niet in terecht
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_instrument_full('xxx', opts, _out=out)
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ""
        testobj.druminst = ['xxx']
        testobj.notes_data_dict = {'xxx': {1: ['i', 'i', 'i']},
                                   'yyy': {2: ['not', 'not', '...', '...'],
                                           3: ['...', '...', '...', 'not']}}
        testobj.all_notes = {'xxx': {1}, 'yyy': {2, 3}}
        testobj.total_length = 4
        with outfile.open('w') as out:
            testobj.print_instrument_full('xxx', opts, _out=out)
        assert outfile.read_text() == "\n"
        assert capsys.readouterr().out == (
                "called get_druminst_order with arg 1\n"
                "called shared.print_or_crop with args"
                " ('iii', '....', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        with outfile.open('w') as out:
            testobj.print_instrument_full('yyy', opts, _out=out)
        assert outfile.read_text() == "\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... ... ... not', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('not not ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_instrument_full('yyy', opts, _out=out)
        assert outfile.read_text() == "... ... ... ...\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... ... ... not', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('not not ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

    # niet geïmplementeerde methode
    def _test_print_drums_full(self, monkeypatch, capsys):
        """unittest for MMPFile.print_drums_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_drums_full(sample_list, printseq, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def test_print_beat_bassline_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_beat_bassline_full
        """
        def mock_get(arg):
            print(f'called get_druminst_order with arg {arg}')
            return arg
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        monkeypatch.setattr(testee, 'get_druminst_order', mock_get)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.total_bblength = 0
        testobj.notes_data_dict = {}
        opts = {'max_events': 4, 'crop_empty': True, 'short_format': False}
        testobj.print_beat_bassline_full('', opts)
        assert capsys.readouterr().out == ""  # print redirection komt hier niet in terecht
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_beat_bassline_full('', opts, _out=out)
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ""
        testobj.total_bblength = 8
        with outfile.open('w') as out:
            testobj.print_beat_bassline_full('', opts, _out=out)
        assert outfile.read_text() == ".\n\n.\n\n"
        assert capsys.readouterr().out == ""
        testobj.notes_data_dict = {'bb': {'x': ['', 'x', '', 'x', 'x', '', 'x', ''], 'y': []}}
        with outfile.open('w') as out:
            testobj.print_beat_bassline_full('xy', opts, _out=out)
        assert outfile.read_text() == "\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('   x      x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('x      x   ', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        opts['short_format'] = True
        with outfile.open('w') as out:
            testobj.print_beat_bassline_full('xy', opts, _out=out)
        assert outfile.read_text() == "\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('xxxx', '........', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('', '........', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_beat_bassline_full('xy', opts, _out=out)
        assert outfile.read_text() == ".\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('xxxx', '........', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('', '........', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 501

    def test_print_all_instruments_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MMPFile.print_all_instruments_full
        """
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        def mock_get(arg):
            print(f'called get_druminst_order with arg {arg}')
            return arg
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        monkeypatch.setattr(testee, 'get_druminst_order', mock_get)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.druminst = []
        testobj.all_notes = {'xxx': set(), 'yyy': set()}
        testobj.total_length = 0
        testobj.total_bblength = 0
        testobj.notes_data_dict = {}
        opts = {'max_events': 4, 'crop_empty': True, 'short_format': False}
        # 528-571
        testobj.print_all_instruments_full([], '', opts)
        assert capsys.readouterr().out == ("")  # print redirection komt hier niet in terecht
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_all_instruments_full([], '', opts, _out=out)
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ("")
        # 531-571
        testobj.druminst = ['xxx']
        testobj.notes_data_dict = {'xxx': {1: ['i', 'i', 'i']},
                                   'yyy': {2: ['not', 'not', '...', '...'],
                                           3: ['...', '...', '...', 'not']}}
        testobj.all_notes = {'xxx': {1}, 'yyy': {2, 3}}
        testobj.total_length = 4
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(['yyy'], '', opts, _out=out)
        assert outfile.read_text() == "yyy:\n\nxxx:\n\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... ... ... not', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('not not ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called get_druminst_order with arg 1\n"
                "called shared.print_or_crop with args ('i   i   i', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 542, 547-544, 550, 554-569
        testobj.total_length = 8
        testobj.total_bblength = 8
        testobj.druminst = []
        testobj.notes_data_dict = {'bb': {'x': ['', 'x', '', 'x', 'x', '', 'x', ''], 'y': []}}
        with outfile.open('w') as out:
            testobj.print_all_instruments_full([], 'xy', opts, _out=out)
        assert outfile.read_text() == "beat-bassline\n\n\nbeat-bassline\n\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 542, 547->544, 550, 559, 565->567, 568
        testobj.druminst = ['xxx']
        testobj.notes_data_dict = {'xxx': {1: ['i', 'i', 'i']},
                                   'yyy': {2: ['not', 'not', '...', '...'],
                                           3: ['...', '...', '...', 'not']},
                                   'bb': {'x': ['', 'x', '', 'x', 'x', '', 'x', ''], 'y': []}}
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(['yyy'], 'xy', opts, _out=out)
        assert outfile.read_text() == ("yyy:\n   ...\n\nxxx:\n   .\n\nbeat-bassline\n   .\n\n\n"
                                       "yyy:\n   ...\n\nxxx:\n   .\n\nbeat-bassline\n   .\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... ... ... not', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('not not ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called get_druminst_order with arg 1\n"
                "called shared.print_or_crop with args ('i   i   i', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called get_druminst_order with arg 1\n"
                "called shared.print_or_crop with args ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 542, 559


def test_get_druminst_order(monkeypatch, capsys):
    """unittest for mmpreader.get_druminst_order
    """
    def mock_get(*args):
        print('called shared.het_inst_name with args', args)
        return 'd'
    monkeypatch.setattr(testee.shared, 'get_inst_name', mock_get)
    assert testee.get_druminst_order(10) == 12
    assert capsys.readouterr().out == ("called shared.het_inst_name with args (-13,)\n")

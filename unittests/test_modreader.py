"""unittests for ./readerapp/modreader.py
"""
import io
import types
import pytest
from readerapp import modreader as testee


class TestModFile:
    """unittests for modreader.ModFile
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for modreader.ModFile object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called ModFile.__init__ with args', args)
        monkeypatch.setattr(testee.ModFile, '__init__', mock_init)
        testobj = testee.ModFile()
        assert capsys.readouterr().out == 'called ModFile.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.__init__
        """
        def mock_read(self, *args):
            print('called ModFile._read_moduledata with args', args)
            return {'name': 'modfile', 'samples': {'sam': ['xxx'], 'ples': ['yyy']}, 'restart': 'x',
                    'playseq': ['play', 'seq'],
                    'highpatt': 'y', 'modtype': 'qqq', 'patterns': ['patt', 'erns']}
        def mock_build(self, *args):
            print('called ModFile._build_pattern_data with args', args)
            return 'patternddata', 'lentab'
        def mock_reorder(self, *args):
            print('called ModFile._reordder_pattern_data with args', args)
            return ['pat', 'tern', 's'], {'play': [1], 'seq': [2]}
        monkeypatch.setattr(testee.ModFile, '_read_moduledata', mock_read)
        monkeypatch.setattr(testee.ModFile, '_build_pattern_data', mock_build)
        monkeypatch.setattr(testee.ModFile, '_reorder_pattern_data', mock_reorder)
        file = tmp_path / 'testmod'
        file.touch()
        filename = str(file)
        testobj = testee.ModFile(filename)
        assert testobj.samples == [('sam', 'xxx'), ('ples', 'yyy')]
        assert testobj.restart == 'x'
        assert testobj.playseq == ['play', 'seq']
        assert testobj.playseq_per_inst == {}
        assert testobj.highpatt == 'y'
        assert testobj.modtype == 'qqq'
        assert testobj.patterns == ['pat', 'tern', 's']
        assert testobj.lengths == [1, 2]
        assert testobj.nondrums == ['xxx', 'yyy']
        assert testobj.drums == []
        assert capsys.readouterr().out == (
                "called ModFile._read_moduledata with args"
                f" (<_io.BufferedReader name='{filename}'>,)\n"
                "called ModFile._build_pattern_data with args (['patt', 'erns'],)\n"
                "called ModFile._reordder_pattern_data with args ('patternddata', 'lentab')\n")

    def test_read_moduledata(self, monkeypatch, capsys):
        """unittest for ModFile._read_trackdata
        """
        class MockMod:
            def __init__(self):
                self._read1count = 0
                self._smpcount = 0
                self._read4count = 0
            def read(self, *args):
                print('called inputfile.read with args', args)
                if args[0] == 20:
                    return b'modulename'
                elif args[0] == 30:
                    self._smpcount += 1
                    return 'samplename'
                elif args[0] == 1:
                    self._read1count += 1
                    return chr(4) if self._read1count == 1 else chr(2)
                elif args[0] == 128:
                    return [0, 1, 1, 2], 2
                elif args[0] == 4:
                    self._read4count += 1
                    if self._read4count == 1:
                        return modtyperead
                    else:
                        return b'0101'
                else:
                    return args[0]
        def mock_get_sample(*args):
            nonlocal getsamplecounter
            getsamplecounter += 1
            print('called get_sample with args', args)
            if getsamplecounter == 1:
                name, stats = 'samplename1', [0, 0, '']
            elif getsamplecounter == 2:
                name, stats = 'samplename2', [1, 0, '']
            elif getsamplecounter == 3:
                name, stats = 'samplename3', [0, 1, '']
            elif getsamplecounter == 4:
                name, stats = 'samplename4', [1, 1, '']
            elif getsamplecounter == 5:
                name, stats = '', [1, 1, '']
            elif getsamplecounter == 6:
                name, stats = '', [1, 0, '']
            elif getsamplecounter == 7:
                name, stats = '', [0, 1, '']
            else:
                name, stats = '', [0, 0, '']
            return name, stats
        def mock_get_playseq(*args):
            print('called get_playseq with args', args)
            return [0, 1, 2, 1], 2
        monkeypatch.setattr(testee, 'get_sample', mock_get_sample)
        monkeypatch.setattr(testee, 'get_playseq', mock_get_playseq)

        testobj = self.setup_testobj(monkeypatch, capsys)
        getsamplecounter = 0
        modtyperead = b'XXXX'
        with pytest.raises(ValueError) as E:
            testobj._read_moduledata(MockMod())
        assert str(E.value) == 'Channel count could not be determined'
        outpred0 = ("called inputfile.read with args (20,)\n"
                    + 31 * ("called inputfile.read with args (30,)\n"
                            "called get_sample with args ('samplename',)\n")
                    + ("called inputfile.read with args (1,)\n"
                       "called inputfile.read with args (1,)\n"
                       "called inputfile.read with args (128,)\n"
                       "called get_playseq with args (([0, 1, 1, 2], 2), 4)\n"
                       "called inputfile.read with args (4,)\n"))
        assert capsys.readouterr().out == outpred0

        getsamplecounter = 0
        modtyperead = b'M.K.'
        channels = 4
        number_of_times = 3 * testee.maxpattlen * channels
        outpred = outpred0 + number_of_times * 'called inputfile.read with args (4,)\n'
        result = testobj._read_moduledata(MockMod())
        assert result['name'] == 'modulename'
        assert result['samples'] == {0: ('samplename1', [0, 0, '']),
                                     1: ('samplename2', [1, 0, '']),
                                     2: ('samplename3', [0, 1, '']),
                                     3: ('samplename4', [1, 1, '']),
                                     4: ('', [1, 1, '']),
                                     6: ('', [0, 1, ''])}
        assert result['restart'] == 2
        assert result['playseq'] == [0, 1, 2, 1]
        assert result['highpatt'] == 2
        assert result['modtype'] == 'M.K.'
        assert result['patterns'] == {0: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      1: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      2: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]]}
        assert capsys.readouterr().out == outpred

        getsamplecounter = 0
        modtyperead = b'4CHN'
        channels = 4
        number_of_times = 3 * testee.maxpattlen * channels
        outpred = outpred0 + number_of_times * 'called inputfile.read with args (4,)\n'
        result = testobj._read_moduledata(MockMod())
        assert result['name'] == 'modulename'
        assert result['samples'] == {0: ('samplename1', [0, 0, '']),
                                     1: ('samplename2', [1, 0, '']),
                                     2: ('samplename3', [0, 1, '']),
                                     3: ('samplename4', [1, 1, '']),
                                     4: ('', [1, 1, '']),
                                     6: ('', [0, 1, ''])}
        assert result['restart'] == 2
        assert result['playseq'] == [0, 1, 2, 1]
        assert result['highpatt'] == 2
        assert result['modtype'] == '4CHN'
        assert result['patterns'] == {0: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      1: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      2: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]]}
        assert capsys.readouterr().out == outpred

        getsamplecounter = 0
        modtyperead = b'FLT4'
        channels = 4
        number_of_times = 3 * testee.maxpattlen * channels
        outpred = outpred0 + number_of_times * 'called inputfile.read with args (4,)\n'
        result = testobj._read_moduledata(MockMod())
        assert result['name'] == 'modulename'
        assert result['samples'] == {0: ('samplename1', [0, 0, '']),
                                     1: ('samplename2', [1, 0, '']),
                                     2: ('samplename3', [0, 1, '']),
                                     3: ('samplename4', [1, 1, '']),
                                     4: ('', [1, 1, '']),
                                     6: ('', [0, 1, ''])}
        assert result['restart'] == 2
        assert result['playseq'] == [0, 1, 2, 1]
        assert result['highpatt'] == 2
        assert result['modtype'] == 'FLT4'
        assert result['patterns'] == {0: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      1: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      2: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]]}
        assert capsys.readouterr().out == outpred

        getsamplecounter = 0
        modtyperead = b'6CHN'
        channels = 6
        number_of_times = 3 * testee.maxpattlen * channels
        outpred = outpred0 + number_of_times * 'called inputfile.read with args (4,)\n'
        result = testobj._read_moduledata(MockMod())
        assert result['name'] == 'modulename'
        assert result['samples'] == {0: ('samplename1', [0, 0, '']),
                                     1: ('samplename2', [1, 0, '']),
                                     2: ('samplename3', [0, 1, '']),
                                     3: ('samplename4', [1, 1, '']),
                                     4: ('', [1, 1, '']),
                                     6: ('', [0, 1, ''])}
        assert result['restart'] == 2
        assert result['playseq'] == [0, 1, 2, 1]
        assert result['highpatt'] == 2
        assert result['modtype'] == '6CHN'
        assert result['patterns'] == {0: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      1: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      2: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]]}
        assert capsys.readouterr().out == outpred
        getsamplecounter = 0
        modtyperead = b'8CHN'
        channels = 8
        number_of_times = 3 * testee.maxpattlen * channels
        outpred = outpred0 + number_of_times * 'called inputfile.read with args (4,)\n'
        result = testobj._read_moduledata(MockMod())
        assert result['name'] == 'modulename'
        assert result['samples'] == {0: ('samplename1', [0, 0, '']),
                                     1: ('samplename2', [1, 0, '']),
                                     2: ('samplename3', [0, 1, '']),
                                     3: ('samplename4', [1, 1, '']),
                                     4: ('', [1, 1, '']),
                                     6: ('', [0, 1, ''])}
        assert result['restart'] == 2
        assert result['playseq'] == [0, 1, 2, 1]
        assert result['highpatt'] == 2
        assert result['modtype'] == '8CHN'
        assert result['patterns'] == {0: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      1: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      2: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]]}
        assert capsys.readouterr().out == outpred

        getsamplecounter = 0
        modtyperead = b'FLT8'
        channels = 8
        number_of_times = 3 * testee.maxpattlen * channels
        outpred = outpred0 + number_of_times * 'called inputfile.read with args (4,)\n'
        result = testobj._read_moduledata(MockMod())
        assert result['name'] == 'modulename'
        assert result['samples'] == {0: ('samplename1', [0, 0, '']),
                                     1: ('samplename2', [1, 0, '']),
                                     2: ('samplename3', [0, 1, '']),
                                     3: ('samplename4', [1, 1, '']),
                                     4: ('', [1, 1, '']),
                                     6: ('', [0, 1, ''])}
        assert result['restart'] == 2
        assert result['playseq'] == [0, 1, 2, 1]
        assert result['highpatt'] == 2
        assert result['modtype'] == 'FLT8'
        assert result['patterns'] == {0: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      1: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]],
                                      2: testee.maxpattlen * [ channels * [[48, 49, 48, 49]]]}
        assert capsys.readouterr().out == outpred

    def test_build_pattern_data(self, monkeypatch, capsys):
        """unittest for ModFile._build_pattern_data
        """
        def mock_get(*args):
            print('called get_notedata with args', args)
            if args[0] == 0:
                return 1, 0, 0, -1
            if args[0] == 1:
                return 0, 10, 0, -1
            if args[0] == 2:
                return 0, 12, 0, -1
            else:  # args[0] == 3
                return 0, 0, 13, -1
        monkeypatch.setattr(testee,'get_notedata', mock_get)
        testobj = self.setup_testobj(monkeypatch, capsys)
        track_data = {}
        assert testobj._build_pattern_data(track_data) == ({}, [])
        assert capsys.readouterr().out == ("")
        track_data = {0: []}
        assert testobj._build_pattern_data(track_data) == ({}, [(0, 64)])
        assert capsys.readouterr().out == ("")
        track_data = {0: [[1, 2], [1, 3]], 1: []}
        assert testobj._build_pattern_data(track_data) == ({0: {0: [2, (0, 10), (0, 12), (1, 10)]}},
                                                           [(0, 2), (1, 64)])
        assert capsys.readouterr().out == ("called get_notedata with args (1,)\n"
                                           "called get_notedata with args (2,)\n"
                                           "called get_notedata with args (1,)\n"
                                           "called get_notedata with args (3,)\n")
        track_data = {0: [[1, 2], [1, 2]]}
        assert testobj._build_pattern_data(track_data) == ({0: {0: [64, (0, 10), (0, 12),
                                                                    (1, 10), (1, 12)]}}, [(0, 64)])
        assert capsys.readouterr().out == ("called get_notedata with args (1,)\n"
                                           "called get_notedata with args (2,)\n"
                                           "called get_notedata with args (1,)\n"
                                           "called get_notedata with args (2,)\n")

    def test_reorder_pattern_data(self, monkeypatch, capsys):
        """unittest for ModFile._reorder_pattern_data
        """
        monkeypatch.setattr(testee.shared, 'per_line', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)

        data, lentab = {}, []
        assert testobj._reorder_pattern_data(data, lentab) == ({}, {})
        assert capsys.readouterr().out == ""

        data = {}
        lentab = [(0, 2)]
        assert testobj._reorder_pattern_data(data, lentab) == ({}, {})
        assert capsys.readouterr().out == ""

        data = {1: {1: []}}
        lentab = [(1, 3)]
        assert testobj._reorder_pattern_data(data, lentab) == ({}, {1: [3]})
        assert capsys.readouterr().out == ""

        data = {1: {1: [2, (0, 10), (1, 12), (2, 10)]}}
        lentab = [(1, 3)]
        assert testobj._reorder_pattern_data(data, lentab) == (
                {1: {1: [2, (0, 10), (1, 12), (2, 10)]}}, {1: [3]})
        assert capsys.readouterr().out == ""

        data = {1: {1: [8, (0, 10), (2, 12)]}}
        lentab = [(1, 8)]
        assert testobj._reorder_pattern_data(data, lentab) == (
                {1: {1: [4, (0, 10), (2, 12)]}}, {1: [4, 4]})
        assert capsys.readouterr().out == ""

        data = {1: {1: [8, (4, 10), (6, 12)]}}
        lentab = [(1, 8)]
        assert testobj._reorder_pattern_data(data, lentab) == (
                {1: {2: [4, (0, 10), (2, 12)]}}, {1: [4, 4]})
        assert capsys.readouterr().out == ""

    def test_process(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.process
        """
        class MockReader:
            "stub"
            def __init__(self):
                "drum samples en de manier waarop ze moeten wordden weergegeven"
                self.assigned = (['xxx', 'yyy', 'xxx+yyy', 'zzz'],
                                 ['x', 'y', 'xy', 'z'], 'xyz')
                self.list_samples = 'list_samples'
            def list_items(self, *args):
                "wordt alleen aangeroepen voor de linker listbox -> instrument samples"
                return ['aaa', 'bbb']
            def get_general_filename(self):
                print('called ReaderApp.get_general_filename')
                return str(tmp_path / 'genfile')
            def get_drums_filename(self):
                print('called ReaderApp.get_drums_filename')
                return str(tmp_path / 'drumsfile')
            def get_instrument_filename(self, name):
                print(f"called ReaderApp.get_instrument_filename with arg '{name}'")
                return str(tmp_path / f'{name}file')
        def mock_split(*args, **kwargs):
            print('called shared.split_up_instruments with args', *args)
            return [], [(1, 'aaa'), (2, 'bbb')], ''
        def mock_split_2(*args, **kwargs):
            print('called shared.split_up_instruments with args', *args)
            return ([(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')],
                    [(1, 'aaa'), (2, 'bbb')], 'xyz')
        def mock_build(*args, **kwargs):
            print('called ModFile.build_pattern_and_playseq_data with args', *args)
            return ['instruments']
        def mock_print_gen(*args, **kwargs):
            print('called ModFile.print_general_data with args', args, kwargs)
        def mock_print_prep_inst(*args):
            print('called ModFile.prepare_print_instruments with args', args)
        def mock_print_prep_drums(*args):
            print('called ModFile.prepare_print_drums with args', args)
        def mock_print_drums(*args):
            print('called ModFile.print_drums with args', args)
        def mock_print_drums_full(*args):
            print('called ModFile.print_drums_full with args', args)
        def mock_print_inst(*args):
            print('called ModFile.print_instrument with args', args)
        def mock_print_inst_full(*args):
            print('called ModFile.print_instrument_full with args', args)
        def mock_print_all_full(*args, **kwargs):
            print('called ModFile.print_all_instruments_full with args', args, kwargs)
        monkeypatch.setattr(testee.shared, 'split_up_instruments', mock_split)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.build_pattern_and_playseq_data = mock_build
        testobj.print_general_data = mock_print_gen
        testobj.prepare_print_instruments = mock_print_prep_inst
        testobj.prepare_print_drums = mock_print_prep_drums
        testobj.print_drums = mock_print_drums
        testobj.print_drums_full = mock_print_drums_full
        testobj.print_instrument = mock_print_inst
        testobj.print_instrument_full = mock_print_inst_full
        testobj.print_all_instruments_full = mock_print_all_full
        mainapp = MockReader()
        testobj.samples = [(1, 'aaa'), (2, 'bbb')]
        testobj.process(mainapp, {'continuous': False, 'single_file': True})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp} ['aaa', 'bbb']\n"
                "called ModFile.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] []\n"
                "called ModFile.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ModFile.prepare_print_drums with args ('',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ModFile.print_general_data with args"
                f" (['instruments'], False, <_io.TextIOWrapper name='{tmp_path}/genfile'"
                " mode='w' encoding='UTF-8'>) {}\n"
                "called ReaderApp.get_general_filename\n"
                "called ModFile.print_all_instruments_full with args"
                " ([(1, 'aaa'), (2, 'bbb')], '', {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        testobj.process(mainapp, {'continuous': True, 'single_file': False})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp} ['aaa', 'bbb']\n"
                "called ModFile.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] []\n"
                "called ModFile.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ModFile.prepare_print_drums with args ('',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ModFile.print_general_data with args (['instruments'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called ModFile.print_instrument_full with args"
                # " ('aaa', {'continuous': True, 'single_file': False},"
                " (1, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called ModFile.print_instrument_full with args"
                # " ('bbb', {'continuous': True, 'single_file': False},"
                " (2, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")
        testobj.samples = [(1, 'aaa'), (2, 'bbb'), (3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'),
                           (6, 'zzz')]
        monkeypatch.setattr(testee.shared, 'split_up_instruments', mock_split_2)
        testobj.process(mainapp, {'continuous': True, 'single_file': False})
        assert capsys.readouterr().out == (
                "called shared.split_up_instruments with args"
                f" {mainapp} ['aaa', 'bbb', 'xxx', 'yyy', 'xxx+yyy', 'zzz']\n"
                "called ModFile.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] [(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')]\n"
                "called ModFile.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ModFile.prepare_print_drums with args ('xyz',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ModFile.print_general_data with args (['instruments'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called ModFile.print_drums_full with args"
                " ('xyz', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called ModFile.print_instrument_full with args"
                # " ('aaa', {'continuous': True, 'single_file': False},"
                " (1, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called ModFile.print_instrument_full with args"
                # " ('bbb', {'continuous': True, 'single_file': False},"
                " (2, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")
        testobj.process(mainapp, {'continuous': False, 'single_file': False})
        assert capsys.readouterr().out == (
                "called shared.split_up_instruments with args"
                f" {mainapp} ['aaa', 'bbb', 'xxx', 'yyy', 'xxx+yyy', 'zzz']\n"
                "called ModFile.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] [(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')]\n"
                "called ModFile.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ModFile.prepare_print_drums with args ('xyz',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ModFile.print_general_data with args (['instruments'], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called ModFile.print_drums with args ('xyz',"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called ModFile.print_instrument with args"
                f" (1, <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called ModFile.print_instrument with args"
                f" (2, <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")

    def test_build_pattern_and_playseq_data(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.build_pattern_and_playseq_data
        """
        def mock_add(*args):
            print('called shared.add_letter_if_drumsample with args', args)
            if args[1] not in [y for x, y in args[2]]:
                return args[0] + 1, args[1], False
            return args[0] + 1, f'{args[1]} ({args[1][0]})', True
        def mock_remove(*args):
            print('called ModFile._remove_duplicate_patterns with args', args)
        def mock_remove_2(*args):
            print('called ModFile._remove_duplicate_drum_patterns with args', args)
        monkeypatch.setattr(testee.shared, 'add_letter_if_drumsample', mock_add)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._remove_duplicate_patterns = mock_remove
        testobj._remove_duplicate_drum_patterns = mock_remove_2
        testobj.samples = []
        assert testobj.build_pattern_and_playseq_data([], []) == []
        assert capsys.readouterr().out == ("")
        testobj.samples = [(0, 'aaa'), (1, 'bbb')]
        nondrums = testobj.samples
        assert testobj.build_pattern_and_playseq_data(nondrums, []) == [(1, 'aaa'), (2, 'bbb')]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args (0, 'aaa', [])\n"
                "called ModFile._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args (1, 'bbb', [])\n"
                "called ModFile._remove_duplicate_patterns with args (2,)\n")
        testobj.samples = [(0, 'aaa'), (1, 'bbb'), (2, 'ccc'), (3, 'ddd')]
        assert testobj.build_pattern_and_playseq_data(nondrums, []) == [
                (1, 'aaa'), (2, 'bbb'), (3, 'ccc'), (4, 'ddd')]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args (0, 'aaa', [])\n"
                "called ModFile._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args (1, 'bbb', [])\n"
                "called ModFile._remove_duplicate_patterns with args (2,)\n"
                "called shared.add_letter_if_drumsample with args (2, 'ccc', [])\n"
                "called ModFile._remove_duplicate_patterns with args (3,)\n"
                "called shared.add_letter_if_drumsample with args (3, 'ddd', [])\n"
                "called ModFile._remove_duplicate_patterns with args (4,)\n")
        drums = testobj.samples[2:]
        assert testobj.build_pattern_and_playseq_data(nondrums, drums) == [
                (1, 'aaa'), (2, 'bbb'), (3, 'ccc (c)'), (4, 'ddd (d)')]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args"
                " (0, 'aaa', [(2, 'ccc'), (3, 'ddd')])\n"
                "called ModFile._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args"
                " (1, 'bbb', [(2, 'ccc'), (3, 'ddd')])\n"
                "called ModFile._remove_duplicate_patterns with args (2,)\n"
                "called shared.add_letter_if_drumsample with args"
                " (2, 'ccc', [(2, 'ccc'), (3, 'ddd')])\n"
                "called shared.add_letter_if_drumsample with args"
                " (3, 'ddd', [(2, 'ccc'), (3, 'ddd')])\n"
                "called ModFile._remove_duplicate_drum_patterns with args"
                " ([(2, 'ccc'), (3, 'ddd')],)\n")

    def test_remove_duplicate_patterns(self, monkeypatch, capsys):
        """unittest for ModFile.remove_duplicate_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.samplenames = [(0, 'xxx')]
        testobj.patterns = {}
        testobj.playseq = []
        testobj.songlen = 0
        testobj.pattern_data = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        with pytest.raises(KeyError):
            testobj._remove_duplicate_patterns(1)
        assert testobj.pattern_data == {}
        assert testobj.playseq_per_inst == {}
        assert capsys.readouterr().out == ("")
        testobj.patterns = {1: {0: 'patt1', 1: 'patt1', 2: 'patt1', 3: 'patt2', 4: 'patt1'},
                            2: {0: 'patt3', 1: 'patt3', 2: 'patt3', 3: 'patt4', 4: 'patt3'}}
        testobj.playseq = [1, 2, 3, 4, 5]
        testobj.songlen = 4
        testobj._remove_duplicate_patterns(1)
        assert testobj.pattern_data == {1: ['patt1', 'patt2']}
        assert testobj.playseq_per_inst == {1: [1, 1, 2, 1, -1]}
        assert capsys.readouterr().out == ""
        testobj.pattern_data = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        testobj.playseq = [1, 2, 0, 4, 5]
        testobj.songlen = 4
        testobj._remove_duplicate_patterns(1)
        assert testobj.pattern_data == {1: ['patt1', 'patt2']}
        assert testobj.playseq_per_inst == {1: [1, 1, 1, 1, -1]}
        testobj.pattern_data = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        testobj.playseq = [1, 2, 0, 3, 5]
        testobj.songlen = 4
        testobj._remove_duplicate_patterns(1)
        assert testobj.pattern_data == {1: ['patt1', 'patt2']}
        assert testobj.playseq_per_inst == {1: [1, 1, 1, 2, -1]}
        assert capsys.readouterr().out == ""

    def test_remove_duplicate_drum_patterns(self, monkeypatch, capsys):
        """unittest for ModFile.remove_duplicate_drum_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {'drums': ''}
        testobj.playseq = [1, 2, 3]
        testobj.songlen = 2
        testobj.playseq_per_inst = {'drums': []}
        samplist = [(1, 's'), (2, 'b'), (3, 'bs')]
        testobj.patterns = {1: {0: [4, (0, 'E 5'), (2, 'E 5')], 1: [4, (0, 'E 5'), (2, 'E 5')],
                                2: [4, (0, 'E 5'), (2, 'E 5')], 3: [4, (1, 'E 5'), (3, 'E 5')],
                                4: [4, (0, 'E 5'), (2, 'E 5')]},
                            2: {0: [4, (1, 'E 5'), (2, 'E 5')], 1: [4, (1, 'E 5'), (2, 'E 5')],
                                2: [4, (1, 'E 5'), (2, 'E 5')], 3: [4, (0, 'E 5'), (4, 'E 5')],
                                4: [4, (1, 'E 5'), (2, 'E 5')]},
                            4: {0: [4, (0, 0)]}}
        testobj._remove_duplicate_drum_patterns(samplist)
        assert testobj.pattern_data['drums'] == [
                {'s': [(0, 'E 5'), (2, 'E 5')], 'b': [(1, 'E 5'), (2, 'E 5')],'len': 4},
                {'s': [(1, 'E 5'), (3, 'E 5')], 'b': [(0, 'E 5'), (4, 'E 5')],'len': 4}]
        assert testobj.playseq_per_inst['drums'] == [1, 1, 2]  # moet dit niet 1, 1, 1, 2, 1 zijn?
        assert capsys.readouterr().out == ""
        testobj.patterns = {1: {0: [4, (0, 'E 5'), (2, 'E 5')], 1: [4, (0, 'E 5'), (2, 'E 5')],
                                2: [4, (0, 'E 5'), (2, 'E 5')], 3: [4, (1, 'E 5'), (3, 'E 5')],
                                4: [4, (0, 'E 5'), (2, 'E 5')]},
                            2: {0: [4, (1, 'E 5'), (2, 'E 5')], 1: [4, (1, 'E 5'), (2, 'E 5')],
                                2: [4, (1, 'E 5'), (2, 'E 5')], 3: [4, (0, 'E 5'), (4, 'E 5')],
                                4: [4, (1, 'E 5'), (2, 'E 5')]},
                            3: {0: [4, (3, 'E 5')]}}
        testobj._remove_duplicate_drum_patterns(samplist)
        assert testobj.pattern_data['drums'] == [
                {'s': [(0, 'E 5'), (2, 'E 5'), (3, 'E 5')],
                 'b': [(1, 'E 5'), (2, 'E 5'), (3, 'E 5')],'len': 4},
                {'s': [(0, 'E 5'), (2, 'E 5')], 'b': [(1, 'E 5'), (2, 'E 5')],'len': 4},
                {'s': [(1, 'E 5'), (3, 'E 5')], 'b': [(0, 'E 5'), (4, 'E 5')],'len': 4}]
        assert testobj.playseq_per_inst['drums'] == [1, 1, 2, 2, 2, 3]  # ??
        assert capsys.readouterr().out == ""
        # 283-285   multi-instrument sample: pattnum in pattlengths and patt[0] > pattlengths[pattnum]
        #           pattnum not in pattlengths
        # 308       seq not in renumber

    def test_prepare_print_drums(self, monkeypatch, capsys):
        """unittest for ModFile.prepare_print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.playseq_per_inst = {'drums': []}
        testobj.lengths = []
        testobj.pattern_data = {'drums': {}}
        testobj.prepare_print_drums('')
        assert testobj.all_drum_tracks == {}
        assert capsys.readouterr().out == ""
        testobj.playseq_per_inst = {'drums': [1, 2, -1, 3]}
        testobj.lengths = [4, 4, 4]
        testobj.pattern_data = {'drums':  [
                {'s': [(0, 'E 5'), (2, 'E 5')], 'b': [(1, 'E 5'), (2, 'E 5')],'len': 4},
                {'s': [], 'b': [(1, ''), (2, '')],'len': 4},
                {'s': [(1, 'E 5'), (3, 'E 5')], 'b': [(0, 'E 5'), (4, 'E 5')],'len': 4}]}
        testobj.prepare_print_drums('')
        assert testobj.all_drum_tracks == {}
        assert capsys.readouterr().out == ""
        testobj.prepare_print_drums('sb')
        assert testobj.all_drum_tracks == {
            's': ['s', '.', 's', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', 's', '.', 's'],
            'b': ['.', 'b', 'b', '.', '.', 'b', 'b', '.', '.', '.', '.', '.', 'b', '.', '.', '.']}
        assert capsys.readouterr().out == ""

    def test_prepare_print_instruments(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.prepare_print_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.playseq_per_inst = {}
        # testobj.lengths = [4, 4, 4]
        testobj.lengths = [0, 4, 4, 4]
        testobj.pattern_data = {}
        instlist = ['aaa', 'bbb']
        testobj.prepare_print_instruments([])
        assert testobj.all_note_tracks == {}
        assert testobj.all_notes == {}
        assert capsys.readouterr().out == ("")
        testobj.pattern_data = {1: {}, 2: {}}
        testobj.playseq_per_inst = {1: [], 2: []}
        testobj.prepare_print_instruments([(1, 0), (2, 1)])
        assert testobj.all_note_tracks == {}
        # assert testobj.all_notes == {0: set(), 1: set()}
        assert testobj.all_notes == {1: set(), 2: set()}
        assert capsys.readouterr().out == ""
        testobj.playseq_per_inst = {1: [1, 2, -1, 3], 2: [-1, 1, 2, 3]}
        testobj.pattern_data = {
                1: [[4, (0, 'E 5'), (2, 'C 5')], [4, (1, 'E 5'), (2, 'C 5')]],
                2: [[4], [4, (1, 'D 5'), (2, 'D 5')]],
                3: [[4, (1, 'E 5'), (3, 'C 5')], [4, (0, 'C 5'), (4, 'E 5')]]}
        testobj.prepare_print_instruments([(1, 0), (2, 1)])
        assert testobj.all_note_tracks == {
                1: {'E 5': ['...', 'E 5', '...', '...', '...', '...', '...', '...',
                            '...', '...', '...', '...'],
                    'C 5': ['...', '...', 'C 5', '...', '...', '...', '...', '...',
                            '...', '...', '...', '...', ]},
                2: {'D 5': ['...', '...', '...', '...', '...', 'D 5', 'D 5', '...',
                            '...', '...', '...', '...']}}
        assert testobj.all_notes == {1: {'E 5', 'C 5'}, 2: {'D 5'}}
        assert capsys.readouterr().out == ""

    def test_print_general_data(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.print_general_data
        """
        def mock_build_header(*args):
            print("called shared.build_header with args", args)
            return ['header']
        def mock_build_inst_list(*args):
            print("called shared.build_inst_list with args", args)
            return ['inst', 'list']
        def mock_build_patt_list(*args):
            print("called shared.build_patt_list with args", args)
            return ['patt', 'list']
        monkeypatch.setattr(testee.shared, 'build_header', mock_build_header)
        monkeypatch.setattr(testee.shared, 'build_inst_list', mock_build_inst_list)
        monkeypatch.setattr(testee.shared, 'build_patt_list', mock_build_patt_list)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.filename = 'xxx'
        testobj.name = 'yyy'
        testobj.playseq = [1, 2, 3, 4]
        testobj.playseq_per_inst = {0: 'pattern', 1: 'pattern', 2: []}
        testobj.print_general_data([(1, 'aaa'), (2, 'bbb')])
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'xxx', 'yyy')\n"
                "called shared.build_inst_list with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called shared.build_patt_list with args (1, 'aaa', 'pattern')\n"
                "called shared.build_patt_list with args (2, 'bbb', [])\n")
        # waarom pakt dit de output niet ook op?
        # header
        # inst
        # list
        # Patterns per instrument:
        #
        # patt
        # list
        # patt
        # list
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_general_data([], full=True, _out=out)
        assert outfile.read_text() == ("header\ninst\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'xxx', 'yyy')\n"
                # "called shared.build_inst_list with args ([(1, 'aaa'), (2, 'bbb')],)\n")
                "called shared.build_inst_list with args ([],)\n")
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb'), (3, 'ccc'), (4, 'ddd')]
        testobj.playseq_per_inst = {0: 'pattern', 1: [], 'drums': 'pattern'}
        with outfile.open('w') as out:
            testobj.print_general_data([(0, 'aaa'), (1, 'bbb'), (2, 'zzz')], _out=out)
        assert outfile.read_text() == ("header\ninst\nlist\n"
                                       "Patterns per instrument:\n\n"
                                       "patt\nlist\n"
                                       "patt\nlist\n"
                                       "patt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'xxx', 'yyy')\n"
                "called shared.build_inst_list with args ([(0, 'aaa'), (1, 'bbb'), (2, 'zzz')],)\n"
                "called shared.build_patt_list with args (0, 'aaa', 'pattern')\n"
                "called shared.build_patt_list with args (1, 'bbb', [])\n"
                "called shared.build_patt_list with args ('', 'Drums', 'pattern')\n")

    def test_print_drums(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.print_drums
        """
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {'drums':  [
                {'s': [(0, 'E 5'), (2, 'E 5')], 'b': [(1, 'E 5'), (2, 'E 5')],'len': 4},
                {'s': [], 'b': [(1, ''), (2, '')],'len': 4},
                {'s': [(1, 'E 5'), (3, 'E 5')], 'b': [(0, 'E 5'), (4, 'E 5')],'len': 4}]}
        testobj.print_drums('sb')
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ""
        with outfile.open('w') as out:
            testobj.print_drums('sb', _out=out)
        assert outfile.read_text() == ("pattern  1:\n"
                                       "            s.s.\n"
                                       "            .bb.\n\n"
                                       "pattern  2:\n"
                                       "            .bb.\n\n"
                                       "pattern  3:\n"
                                       "            .s.s\n"
                                       "            b...\n\n")
        assert capsys.readouterr().out == ""

    def test_print_instrument(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.print_instrument
        """
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {1: []}
        testobj.print_instrument(1)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ""
        testobj.pattern_data = {1: [[4]]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, _out=out)
        assert capsys.readouterr().out == ""
        # testobj.pattern_data = {1: [[4, (1, 'x')]]}
        # with outfile.open('w') as out:
        #     testobj.print_instrument(1, _out=out)
        # assert capsys.readouterr().out == ""
        testobj.pattern_data = {
                1: [[4, (0, 'E 5'), (2, 'C 5')], [4, (1, 'E 5'), (2, 'C 5')]],
                2: [[4], [4, (1, ''), (2, '')]],
                3: [[4, (1, 'E 5'), (3, 'C 5')], [4, (0, 'C 5'), (4, 'E 5')]]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, _out=out)
        assert outfile.read_text() == ("pattern  1:\n"
                                       "            E 5 ... ... ...\n"
                                       "            ... ... C 5 ...\n\n"
                                       "pattern  2:\n"
                                       "            ... E 5 ... ...\n"
                                       "            ... ... C 5 ...\n\n")
        assert capsys.readouterr().out == ""

    def test_print_drums_full(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.print_drums_full
        """
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        printseq = 'xy'
        testobj.lengths = []
        testobj.all_drum_tracks = []
        testobj.print_drums_full(printseq, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ''
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, _out=out)
        assert outfile.read_text() == ''
        assert capsys.readouterr().out == ("")
        testobj.lengths = [3, 3, 3]
        testobj.all_drum_tracks = {'x': [], 'y': []}
        opts = {'max_events': 4, 'short_format': True, 'crop_empty': False}
        with outfile.open('w') as out:
            testobj.print_drums_full('', opts, _out=out)
        assert outfile.read_text() == ".\n\n.\n\n"
        assert capsys.readouterr().out == ""
        testobj.all_drum_tracks = {'x': ['x', ' ', 'x', 'x', ' ', 'x', ' ', 'x', ' '],
                                   'y': [' ', 'y', ' ', 'y', ' ', 'y', ' ', 'y', 'y']}
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, _out=out)
        assert outfile.read_text() == "\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('x xx x x', '........', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' y y y y', '........', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                )
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': True}
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, _out=out)
        assert outfile.read_text() == "\n\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('x       x   x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    x       x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, _out=out)
        assert outfile.read_text() == ".\n\n.\n\n.\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('x       x   x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    x       x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

    def test_print_instrument_full(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.print_instrument_full
        """
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.lengths = []
        testobj.all_note_tracks = {}
        testobj.all_notes = {}
        opts = {'max_events': 4, 'crop_empty': False}  # short_format is hier niet interessant
        sample = 'xxx'
        testobj.print_instrument_full(sample, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ("")
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == ("")
        assert capsys.readouterr().out == ("")
        testobj.lengths = [4, 4, 4, 4]
        testobj.all_note_tracks = {'xxx': {}, 'yyy': {} }
        testobj.all_notes = {'xxx': [], 'yyy': []}
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == "...\n\n...\n\n...\n\n...\n\n"
        assert capsys.readouterr().out == ("")

        testobj.all_note_tracks = {
                'xxx': {'D#4': ['...', '...', '...', 'D#4', '...', 'D#4', '...', 'D#4',
                                '...', '...', '...', '...', '...', '...', '...', '...'],
                        'B 3': ['B 3', '...', 'B 3', '...', '...', '...', '...', '...',
                                '...', '...', '...', '...', 'B 3', 'B 3', 'B 3', 'B 3']},
                'yyy': {'D#4': ['...', '...', '...', '...', '...', '...', '...', 'D#4',
                                '...', 'D#4', '...', 'D#4', '...', '...', '...', '...'],
                        'B 3': ['...', '...', '...', '...', 'B 3', '...', 'B 3', '...',
                                '...', '...', '...', '...', 'B 3', 'B 3', 'B 3', 'B 3']}}
        testobj.all_notes = {'xxx': ['D#4', 'B 3'], 'yyy': ['D#4', 'B 3']}
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == "\n\n\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('... ... ... D#4', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... B 3 ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... D#4', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 B 3 B 3 B 3', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        opts = {'max_events': 3, 'crop_empty': True}
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == "\n\n\n\n\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... B 3', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4 ... D#4', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 B 3 B 3', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == "...\n\n...\n\n...\n\n...\n\n...\n\n...\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... B 3', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4 ... D#4', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... ...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 B 3 B 3', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 494: print_instrument_full - interval == -1  <== opts['max_events'] == -1

    def test_print_all_instruments_full(self, monkeypatch, capsys, tmp_path):
        """unittest for ModFile.print_all_instruments_full
        """
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.lengths = []
        testobj.all_drum_tracks = {}
        testobj.all_note_tracks = {}
        testobj.all_notes = {}
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        instlist = [(1, 'xxx'), (2, 'yyy')]
        printseq = 'xy'
        testobj.print_all_instruments_full(instlist, printseq, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ("")
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, stream=out)
        assert outfile.read_text() == ("\n")
        assert capsys.readouterr().out == ("")
        testobj.lengths = [3, 3, 3]
        # testobj.all_drum_tracks = {'x': [], 'y': []}
        # testobj.all_note_tracks = {'xxx': {}, 'yyy': {} }
        # testobj.all_notes = {'xxx': [], 'yyy': []}
        opts['short_format'] = True
        # with outfile.open('w') as out:
        #     testobj.print_all_instruments_full(instlist, printseq, opts, stream=out)
        # assert outfile.read_text() == ("xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n\n\n"
        #                                "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n\n\n"
        #                                "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n\n\n")
        # assert capsys.readouterr().out == (
        #         "called shared.print_or_crop with args ('', '....', False,"
        #         f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
        #         "called shared.print_or_crop with args ('', '....', False,"
        #         f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
        #         "called shared.print_or_crop with args ('', '....', False,"
        #         f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
        #         "called shared.print_or_crop with args ('', '....', False,"
        #         f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
        #         "called shared.print_or_crop with args ('', '.', False,"
        #         f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
        #         "called shared.print_or_crop with args ('', '.', False,"
        #         f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        testobj.all_drum_tracks = {'x': ['x', ' ', 'x', 'x', ' ', 'x', ' ', 'x', ' '],
                                   'y': [' ', 'y', ' ', 'y', ' ', 'y', ' ', 'y', 'y']}
        testobj.all_note_tracks = {
                1: {'D#4': ['...', '...', '...', 'D#4', '...', 'D#4', '...', 'D#4', '...'],
                    'B 3': ['B 3', '...', 'B 3', '...', '...', '...', 'B 3', 'B 3', 'B 3']},
                2: {'D#4': ['...', 'D#4', '...', '...', '...', '...', 'D#4', '...', 'D#4'],
                    'B 3': ['B 3', 'B 3', '...', 'B 3', 'B 3', '...', '...', '...', '...' ]}}
        testobj.all_notes = {1: ['D#4', 'B 3'], 2: ['D#4', 'B 3']}
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n\nyyy:\n\ndrums:\n\n"
                                       "xxx:\n\nyyy:\n\ndrums:\n\n"
                                       "xxx:\n\nyyy:\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('... ... ... D#4', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... B 3 ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 B 3 ... B 3', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('x xx', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' y y', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... D#4', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... B 3 B 3', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... D#4 ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' x x', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' y y', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        opts['short_format'] = False
        opts['crop_empty'] = True
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n\nyyy:\n\ndrums:\n\n"
                                       "xxx:\n\nyyy:\n\ndrums:\n\n"
                                       "xxx:\n\nyyy:\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('... ... ... D#4', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... B 3 ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 B 3 ... B 3', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('x       x   x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... D#4', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... B 3 B 3', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... D#4 ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    x       x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n   .\n\n"
                                       "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n   .\n\n"
                                       "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n   .\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('... ... ... D#4', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... B 3 ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 B 3 ... B 3', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('x       x   x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... D#4 ... D#4', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... B 3 B 3', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('... ... D#4 ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3 ... ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    x       x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")


def test_get_sample():
    """unittest for modreader.get_sample
    """
    data = 22 * [0x00] + [0x01, 0x00, 0x65]
    assert testee.get_sample(data) == ("", [1, 0, 101])
    data = [0x00] + 21 * [0x65] + [0x01, 0x00, 0x65]
    assert testee.get_sample(data) == (21 * "e", [1, 0, 101])
    data = 3 * [0x65] + [0x00] + 18 * [0x65] + [0x01, 0x00, 0x65]
    assert testee.get_sample(data) == (21 * "e", [1, 0, 101])
    data = 3 * [0x65] + 19 * [0x00] + [0x01, 0x00, 0x65]
    assert testee.get_sample(data) == ("eee", [1, 0, 101])


def test_get_playseq():
    """unittest for modreader.get_playseq
    """
    data = [0x01, 0x01, 0x01, 0x02, 0x03, 0x02, 0x03, 0x02]
    assert testee.get_playseq(data, 0) == ([], 0)
    assert testee.get_playseq(data, 1) == ([1], 1)
    assert testee.get_playseq(data, 2) == ([1, 1], 1)
    assert testee.get_playseq(data, 3) == ([1, 1, 1], 1)
    assert testee.get_playseq(data, 4) == ([1, 1, 1, 2], 2)
    assert testee.get_playseq(data, 5) == ([1, 1, 1, 2, 3], 3)
    assert testee.get_playseq(data, 6) == ([1, 1, 1, 2, 3, 2], 3)
    assert testee.get_playseq(data, 7) == ([1, 1, 1, 2, 3, 2, 3], 3)
    assert testee.get_playseq(data, 8) == ([1, 1, 1, 2, 3, 2, 3, 2], 3)
    assert testee.get_playseq(data, 8) == ([1, 1, 1, 2, 3, 2, 3, 2], 3)


def test_get_notedata():
    """unittest for modreader.get_notedata
    """
    assert testee.get_notedata([0x00, 0x00, 0x00, 0x00]) == (0, 0, 0, 0)
    assert testee.get_notedata([0x00, 0x38, 0x00, 0x00]) == (0, 'B 6', 0, 0)
    assert testee.get_notedata([0x10, 0x3C, 0x00, 0x00]) == (16, 'A#6', 0, 0)
    assert testee.get_notedata([0x20, 0x3F, 0x00, 0x00]) == (32, 'A 6', 0, 0)
    assert testee.get_notedata([0x30, 0x43, 0x00, 0x00]) == (48, 'G#6', 0, 0)
    assert testee.get_notedata([0x40, 0x47, 0x00, 0x00]) == (64, 'G 6', 0, 0)
    assert testee.get_notedata([0x50, 0x4B, 0x00, 0x00]) == (80, 'F#6', 0, 0)
    assert testee.get_notedata([0x60, 0x50, 0x00, 0x00]) == (96, 'F 6', 0, 0)
    assert testee.get_notedata([0x70, 0x55, 0x00, 0x00]) == (112, 'E 6', 0, 0)
    assert testee.get_notedata([0x80, 0x5A, 0x00, 0x00]) == (128, 'D#6', 0, 0)
    assert testee.get_notedata([0x90, 0x5F, 0x00, 0x00]) == (144, 'D 6', 0, 0)
    assert testee.get_notedata([0xA0, 0x65, 0x00, 0x00]) == (160, 'C#6', 0, 0)
    assert testee.get_notedata([0xB0, 0x6B, 0x00, 0x00]) == (176, 'C 6', 0, 0)
    assert testee.get_notedata([0xC0, 0x71, 0x00, 0x00]) == (192, 'B 5', 0, 0)
    assert testee.get_notedata([0xD0, 0x78, 0x00, 0x00]) == (208, 'A#5', 0, 0)
    assert testee.get_notedata([0xE0, 0x7F, 0x00, 0x00]) == (224, 'A 5', 0, 0)
    assert testee.get_notedata([0xF0, 0x87, 0x00, 0x00]) == (240, 'G#5', 0, 0)
    assert testee.get_notedata([0x00, 0x8F, 0x10, 0x00]) == (1, 'G 5', 0, 0)
    assert testee.get_notedata([0x00, 0x97, 0x20, 0x00]) == (2, 'F#5', 0, 0)
    assert testee.get_notedata([0x00, 0xA0, 0x30, 0x00]) == (3, 'F 5', 0, 0)
    assert testee.get_notedata([0x00, 0xAA, 0x40, 0x00]) == (4, 'E 5', 0, 0)
    assert testee.get_notedata([0x00, 0xB4, 0x50, 0x00]) == (5, 'D#5', 0, 0)
    assert testee.get_notedata([0x00, 0xBE, 0x60, 0x00]) == (6, 'D 5', 0, 0)
    assert testee.get_notedata([0x00, 0xCA, 0x70, 0x00]) == (7, 'C#5', 0, 0)
    assert testee.get_notedata([0x00, 0xD6, 0x80, 0x00]) == (8, 'C 5', 0, 0)
    assert testee.get_notedata([0x00, 0xE2, 0x90, 0x00]) == (9, 'B 4', 0, 0)
    assert testee.get_notedata([0x00, 0xF0, 0xA0, 0x00]) == (10, 'A#4', 0, 0)
    assert testee.get_notedata([0x00, 0xFE, 0xB0, 0x00]) == (11, 'A 4', 0, 0)
    assert testee.get_notedata([0x01, 0x0D, 0xC0, 0x00]) == (12, 'G#4', 0, 0)
    assert testee.get_notedata([0x01, 0x1D, 0xD0, 0x00]) == (13, 'G 4', 0, 0)
    assert testee.get_notedata([0x01, 0x2E, 0xE0, 0x00]) == (14, 'F#4', 0, 0)
    assert testee.get_notedata([0x01, 0x40, 0xF0, 0x00]) == (15, 'F 4', 0, 0)
    assert testee.get_notedata([0x01, 0x53, 0x01, 0x00]) == (0, 'E 4', 1, 0)
    assert testee.get_notedata([0x01, 0x68, 0x02, 0x00]) == (0, 'D#4', 2, 0)
    assert testee.get_notedata([0x01, 0x7D, 0x03, 0x00]) == (0, 'D 4', 3, 0)
    assert testee.get_notedata([0x01, 0x94, 0x04, 0x00]) == (0, 'C#4', 4, 0)
    assert testee.get_notedata([0x01, 0xAC, 0x05, 0x00]) == (0, 'C 4', 5, 0)
    assert testee.get_notedata([0x01, 0xC5, 0x06, 0x00]) == (0, 'B 3', 6, 0)
    assert testee.get_notedata([0x01, 0xE0, 0x07, 0x00]) == (0, 'A#3', 7, 0)
    assert testee.get_notedata([0x01, 0xFC, 0x08, 0x00]) == (0, 'A 3', 8, 0)
    assert testee.get_notedata([0x02, 0x1A, 0x09, 0x00]) == (0, 'G#3', 9, 0)
    assert testee.get_notedata([0x02, 0x3A, 0x0A, 0x00]) == (0, 'G 3', 10, 0)
    assert testee.get_notedata([0x02, 0x5C, 0x0B, 0x00]) == (0, 'F#3', 11, 0)
    assert testee.get_notedata([0x02, 0x80, 0x0C, 0x00]) == (0, 'F 3', 12, 0)
    assert testee.get_notedata([0x02, 0xA6, 0x0D, 0x00]) == (0, 'E 3', 13, 0)
    assert testee.get_notedata([0x02, 0xD0, 0x0E, 0x00]) == (0, 'D#3', 14, 0)
    assert testee.get_notedata([0x02, 0xFA, 0x0F, 0x01]) == (0, 'D 3', 15, 1)
    assert testee.get_notedata([0x03, 0x28, 0x00, 0x08]) == (0, 'C#3', 0, 8)
    assert testee.get_notedata([0x03, 0x58, 0x00, 0x0B]) == (0, 'C 3', 0, 11)
    assert testee.get_notedata([0x03, 0x8A, 0x00, 0x0F]) == (0, 'B 2', 0, 15)
    assert testee.get_notedata([0x03, 0xC0, 0x00, 0x10]) == (0, 'A#2', 0, 16)
    assert testee.get_notedata([0x03, 0xF8, 0x00, 0x20]) == (0, 'A 2', 0, 32)
    assert testee.get_notedata([0x04, 0x34, 0x00, 0x30]) == (0, 'G#2', 0, 48)
    assert testee.get_notedata([0x04, 0x74, 0x00, 0x80]) == (0, 'G 2', 0, 128)
    assert testee.get_notedata([0x04, 0xB8, 0x00, 0x88]) == (0, 'F#2', 0, 136)
    assert testee.get_notedata([0x05, 0x00, 0x00, 0xA0]) == (0, 'F 2', 0, 160)
    assert testee.get_notedata([0x05, 0x4C, 0x00, 0xFF]) == (0, 'E 2', 0, 255)
    assert testee.get_notedata([0x05, 0xA0, 0x00, 0x00]) == (0, 'D#2', 0, 0)
    assert testee.get_notedata([0x05, 0xF4, 0x00, 0x00]) == (0, 'D 2', 0, 0)
    assert testee.get_notedata([0x06, 0x50, 0x00, 0x00]) == (0, 'C#2', 0, 0)
    assert testee.get_notedata([0x06, 0xB0, 0x00, 0x00]) == (0, 'C 2', 0, 0)
    assert testee.get_notedata([0xD1, 0x0D, 0x0D, 0x0D]) == (208, 'G#4', 13, 13)
    assert testee.get_notedata([0x02, 0xD0, 0xD0, 0xD0]) == (13, 'D#3', 0, 208)

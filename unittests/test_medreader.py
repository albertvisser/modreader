"""unittests for ./readerapp/medreader.py
"""
import io
import types
import pytest
from readerapp import medreader as testee


class TestMedModule:
    """unittests for medreader.MedModule
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for medreader.MedModule object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called MedModule.__init__ with args', args)
        monkeypatch.setattr(testee.MedModule, '__init__', mock_init)
        testobj = testee.MedModule()
        assert capsys.readouterr().out == 'called MedModule.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.__init__
        """
        def mock_read(self, *args):
            print('called MedModule._read_songdata with args', args)
            return {'modtype': 'MMD1', 'blockcount': 6, 'songlen': 12,
                    'raw_playseq': [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4, 5],
                    'sample_count': 2, 'samplenames': [('1', '1.smp'), ('2', '2.smp')],
                    'blockstart_list': [1, 2, 3, 4, 5, 6]}
        def mock_read_patt(self, *args):
            print('called MedModule._read_patterndata with args', args)
            return ['pattern', 'data']
        def mock_trunc_patt(self, *args):
            print('called MedModule._truncate_patterns with args', args)
            return [], [], []
        def mock_trunc_patt_2(self, *args):
            print('called MedModule._truncate_patterns with args', args)
            return (['pattern', 'data'], 12 * [[4]], 12 * [['x']])
                    # ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm'])
        def mock_gather(self, *args):
            print('called MedModule._gather_events_and_sampledata with args', args)
            return ['all', 'events'], ['sample', 'names']
        monkeypatch.setattr(testee.MedModule, '_read_songdata', mock_read)
        monkeypatch.setattr(testee.MedModule, '_read_patterndata', mock_read_patt)
        monkeypatch.setattr(testee.MedModule, '_truncate_patterns', mock_trunc_patt)
        monkeypatch.setattr(testee.MedModule, '_gather_events_and_sampledata', mock_gather)
        file = tmp_path / 'test.med'
        filename = str(file)
        file.touch()
        with pytest.raises(ValueError) as E:
            testobj = testee.MedModule(filename)
        assert str(E.value) == 'Empty module !?'
        assert capsys.readouterr().out == (
                "called MedModule._read_songdata with args"
                f" (<_io.BufferedReader name='{tmp_path}/test.med'>,)\n"
                "called MedModule._read_patterndata with args"
                f" (<_io.BufferedReader name='{tmp_path}/test.med'>, [1, 2, 3, 4, 5, 6])\n"
                "called MedModule._truncate_patterns with args (['pattern', 'data'],)\n")
        monkeypatch.setattr(testee.MedModule, '_truncate_patterns', mock_trunc_patt_2)
        testobj = testee.MedModule(filename)
        assert testobj.filename == filename
        assert testobj.pattern_data == {}
        assert testobj.pattern_lengths == []
        assert testobj.modtype == 'MMD1'
        assert testobj.pattern_count == 6
        assert testobj.songlen == 12
        assert testobj.raw_playseq == [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4, 5]
        assert testobj.sample_count == 2
        assert testobj.samplenames == ['sample', 'names']
        assert testobj.pattern_data == {}
        assert testobj.playseq == 12 * ['x']
        assert testobj.all_pattern_lengths == 12 * [4]
        assert testobj._all_events == ['all', 'events']
        assert testobj.nondrums == ['a', 'a']
        assert testobj.drums == []
        assert capsys.readouterr().out == (
                "called MedModule._read_songdata with args"
                f" (<_io.BufferedReader name='{tmp_path}/test.med'>,)\n"
                "called MedModule._read_patterndata with args"
                f" (<_io.BufferedReader name='{tmp_path}/test.med'>, [1, 2, 3, 4, 5, 6])\n"
                "called MedModule._truncate_patterns with args (['pattern', 'data'],)\n"
                "called MedModule._gather_events_and_sampledata with args"
                " ([('1', '1.smp'), ('2', '2.smp')], ['pattern', 'data'])\n")

    def test_read_songdata(self, monkeypatch, capsys):
        """unittest for MedModule._read_songdata
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockMed:
            "stub"
            def seek(self, number):
                print(f'called _med.seek with arg {number}')
            def read(self, number):
                print(f'called _med.read with arg {number}')
                return [b'xxxx']
        def mock_read(number):
            print(f'called _med.read with arg {number}')
            if number == 52:
                return medread_52
            elif number == 788:
                return medread_788
            elif number == 63:
                return medread_63
            else:
                return number
        def mock_readp(*args):
            print('called read_pointer with args', args)
            return 10
        def mock_reads(*args):
            print('called read_string with args', args)
            return 'xxx'
        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        monkeypatch.setattr(testee, 'read_pointer', mock_readp)
        monkeypatch.setattr(testee, 'read_string', mock_reads)
        _med = MockMed()
        testobj = self.setup_testobj(monkeypatch, capsys)
        with pytest.raises(ValueError) as E:
            testobj._read_songdata(_med)
        assert str(E.value) == 'Not a valid MED module'
        assert capsys.readouterr().out == (
                "called _med.read with arg 52\n"
                "called struct.unpack with args ('>4s9L4HhBB', [b'xxxx'])\n")
        medread_52 = [b'MMD1', 139342, 52, 0, 16000, 0, 840, 0, 17140, 0, 0, 0, 0, 0, -1, 0, 0]
        medread_788 = 504 * [0] + [28, 85] + 256 * [1] + 22 * [0] + [22]
        medread_63 = [0, 16112, 22, 4, 0, 0, 16216, 22, 42, 0, 16200] + 12 * [0]
        _med.read = mock_read
        testobj = self.setup_testobj(monkeypatch, capsys)
        result = testobj._read_songdata(_med)
        assert result['blockcount'] == 28
        assert result['songlen'] == 85
        assert result['raw_playseq'] == 256 * [1]
        assert result['sample_count'] == 22
        assert result['blockstart_list'] == 28 * [10]
        assert testobj.songdesc == 'xxx'
        assert result['samplenames'] == 22 * ['xxx']
        assert capsys.readouterr().out == (
                ("called _med.read with arg 52\n"
                 f"called struct.unpack with args ('>4s9L4HhBB', {medread_52})\n"
                 "called _med.seek with arg 52\n"
                 "called _med.read with arg 788\n"
                 f"called struct.unpack with args ('>504BHH256BHBbbb16bbb', {medread_788})\n"
                 "called _med.seek with arg 16000\n")
                + 28 * f"called read_pointer with args ({_med},)\n"
                + "called _med.seek with arg 840\n"
                + 22 * f"called read_pointer with args ({_med},)\n"
                + ("called _med.seek with arg 17140\n"
                   "called _med.read with arg 63\n"
                   f"called struct.unpack with args ('>LLHHLLLHH7L7B', {medread_63})\n"
                   "called _med.seek with arg 0\n"
                   f"called read_string with args ({_med}, 0)\n"
                   "called _med.seek with arg 16216\n")
                + 22 * f"called read_string with args ({_med}, 42)\n")

    def test_read_patterndata(self, monkeypatch, capsys):
        """unittest for MedModule._read_patterndata
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockMed:
            "stub"
            def seek(self, number):
                print(f'called _med.seek with arg {number}')
            def read(self, number):
                if number == 2:
                    return [4, 8]
                elif number == 3:
                    return [0, 1, 2]
                elif number == 4:
                    return [0, 1, 2, 3]
                elif number == 8:
                    return [4, 8, 20]
                elif number == 12:
                    return [10, 11, 12]
                else:
                    return number
        # def mock_reads(*args):
        #     print('called read_string with args', args)
        #     return 'xxx'
        def mock_mmd0(*args):
            print('called mmd0_decode with args', args)
            return 1, 2, 'yyy', 0
        def mock_mmd1(*args):
            print('called mmd1_decode with args', args)
            return 2, 1, 'qqq', 'rrr'
        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        # monkeypatch.setattr(testee, 'read_string', mock_reads)
        monkeypatch.setattr(testee, 'mmd0_decode', mock_mmd0)
        monkeypatch.setattr(testee, 'mmd1_decode', mock_mmd1)
        _med = MockMed()
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._read_patterndata(_med, []) == []
        assert capsys.readouterr().out == ''
        testobj.modtype = 'MMD0'
        assert testobj._read_patterndata(_med, [100, 200]) == [
                (9, [8, [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)]]),
                (9, [8, [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)],
                     [(1, 2), (1, 2), (1, 2), (1, 2)], [(1, 2), (1, 2), (1, 2), (1, 2)]])]
        assert capsys.readouterr().out == (
                ("called _med.seek with arg 100\n"
                 "called struct.unpack with args ('BB', [4, 8])\n")
                + 36 * ("called struct.unpack with args ('3B', [0, 1, 2])\n"
                        "called mmd0_decode with args ([0, 1, 2],)\n")
                + ("called _med.seek with arg 200\n"
                 "called struct.unpack with args ('BB', [4, 8])\n")
                + 36 * ("called struct.unpack with args ('3B', [0, 1, 2])\n"
                        "called mmd0_decode with args ([0, 1, 2],)\n"))
        testobj.modtype = 'MMD1'
        assert testobj._read_patterndata(_med, [100, 200]) == [
                (9, [[(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)]]),
                (9, [[(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)]])]
        assert capsys.readouterr().out == (
                ("called _med.seek with arg 100\n"
                 "called struct.unpack with args ('>HHL', [4, 8, 20])\n")
                + 36 * ("called struct.unpack with args ('4B', [0, 1, 2, 3])\n"
                        "called mmd1_decode with args ([0, 1, 2, 3],)\n")
                + ("called _med.seek with arg 200\n"
                 "called struct.unpack with args ('>HHL', [4, 8, 20])\n")
                + 36 * ("called struct.unpack with args ('4B', [0, 1, 2, 3])\n"
                        "called mmd1_decode with args ([0, 1, 2, 3],)\n"))

    def test_truncate_patterns(self, monkeypatch, capsys):
        """unittest for MedModule._truncate_patterns
        """
        pattdata = [(4, [[(0, 1), (0, 1), (0, 1), (0, 1)], [(0, 1), (0, 1), (0, 1), (0, 1)],
                         [(0, 1), (0, 1), (0, 1), (0, 1)], [(0, 1), (0, 1), (0, 1), (0, 1)]]),
                    (9, [[(2, 1), (2, 1), (2, 1), (2, 1)],
                         [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                         [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                         [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                         [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)]]),
                    (3, [[(1, 0), (1, 0), (1, 0), (1, 0)],
                         [(1, 0), (1, 0), (1, 0), (1, 0)], [(1, 0), (1, 0), (1, 0), (1, 0)]])]
        monkeypatch.setattr(testee.shared, 'per_line', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)
        result = testobj._truncate_patterns(pattdata)
        assert result[0] == [
                (4, [[(0, 1), (0, 1), (0, 1), (0, 1)], [(0, 1), (0, 1), (0, 1), (0, 1)],
                     [(0, 1), (0, 1), (0, 1), (0, 1)], [(0, 1), (0, 1), (0, 1), (0, 1)]]),
                (4, [[(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)]]),
                (4, [[(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)],
                     [(2, 1), (2, 1), (2, 1), (2, 1)], [(2, 1), (2, 1), (2, 1), (2, 1)]]),
                (1, [[(2, 1), (2, 1), (2, 1), (2, 1)]]),
                (3, [[(1, 0), (1, 0), (1, 0), (1, 0)], [(1, 0), (1, 0), (1, 0), (1, 0)],
                     [(1, 0), (1, 0), (1, 0), (1, 0)]])]
        assert result[1] == {0: [4], 1: [4, 4, 1], 2: [3]}
        assert result[2] == {0: [0], 1: [1, 2, 3], 2: [4]}
        assert capsys.readouterr().out == ""

    def test_gather_events_and_sampledata(self, monkeypatch, capsys):
        """unittest for MedModule._gather_events_and_sampledata
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_lengths = []
        samplenames = ['xxx', 'yyy', 'zzz', 'qqq']
        pattern_data = [
                (4, [[(0, 1), (1, 2), (2, 3), (3, 4)], [(0, 1), (1, 2), (2, 3), (3, 4)],
                     [(0, 1), (1, 2), (2, 3), (3, 4)], [(0, 1), (1, 2), (2, 3), (3, 4)]]),
                (1, [[(2, 2), (2, 2), (2, 2), (2, 2)]])]
        result = testobj._gather_events_and_sampledata(samplenames, pattern_data)
        assert result[0] == {0: {2: {'len': 4, 1: [0, 1, 2, 3]}, 3: {'len': 4, 2: [0, 1, 2, 3]},
                                 4: {'len': 4, 3: [0, 1, 2, 3]}},
                             1: {2: {'len': 1, 2: [0, 0, 0, 0]}}}
        assert result[1] == [(1, 'yyy'), (2, 'zzz'), (3, 'qqq')]
        assert capsys.readouterr().out == ""

    def test_process(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.process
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
            print('called MedModule.build_pattern_and_playseq_data with args', *args)
            return ['instruments']
        def mock_print_gen(*args, **kwargs):
            print('called MedModule.print_general_data with args', args, kwargs)
        def mock_print_prep_inst(*args):
            print('called MedModule.prepare_print_instruments with args', args)
        def mock_print_prep_drums(*args):
            print('called MedModule.prepare_print_drums with args', args)
        def mock_print_drums(*args):
            print('called MedModule.print_drums with args', args)
        def mock_print_drums_full(*args):
            print('called MedModule.print_drums_full with args', args)
        def mock_print_inst(*args):
            print('called MedModule.print_instrument with args', args)
        def mock_print_inst_full(*args):
            print('called MedModule.print_instrument_full with args', args)
        def mock_print_all_full(*args, **kwargs):
            print('called MedModule.print_all_instruments_full with args', args, kwargs)
        monkeypatch.setattr(testee.shared, 'split_up_instruments', mock_split)
        mainapp = MockReader()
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
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb')]
        testobj.process(mainapp, {'continuous': False, 'single_file': True})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp} ['aaa', 'bbb']\n"
                "called MedModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] []\n"
                "called MedModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called MedModule.prepare_print_drums with args ('',)\n"
                "called ReaderApp.get_general_filename\n"
                "called MedModule.print_general_data with args"
                f" (['instruments'], False, <_io.TextIOWrapper name='{tmp_path}/genfile'"
                " mode='w' encoding='UTF-8'>) {}\n"
                "called ReaderApp.get_general_filename\n"
                "called MedModule.print_all_instruments_full with args"
                " ([(1, 'aaa'), (2, 'bbb')], '', {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        testobj.process(mainapp, {'continuous': True, 'single_file': False})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp} ['aaa', 'bbb']\n"
                "called MedModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] []\n"
                "called MedModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called MedModule.prepare_print_drums with args ('',)\n"
                "called ReaderApp.get_general_filename\n"
                "called MedModule.print_general_data with args (['instruments'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called MedModule.print_instrument_full with args"
                " ('aaa', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called MedModule.print_instrument_full with args"
                " ('bbb', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb'), (3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'),
                               (6, 'zzz')]
        monkeypatch.setattr(testee.shared, 'split_up_instruments', mock_split_2)
        testobj.process(mainapp, {'continuous': True, 'single_file': False})
        assert capsys.readouterr().out == (
                "called shared.split_up_instruments with args"
                f" {mainapp} ['aaa', 'bbb', 'xxx', 'yyy', 'xxx+yyy', 'zzz']\n"
                "called MedModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] [(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')]\n"
                "called MedModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called MedModule.prepare_print_drums with args ('xyz',)\n"
                "called ReaderApp.get_general_filename\n"
                "called MedModule.print_general_data with args (['instruments'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called MedModule.print_drums_full with args"
                " ('xyz', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called MedModule.print_instrument_full with args"
                " ('aaa', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called MedModule.print_instrument_full with args"
                " ('bbb', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")
        testobj.process(mainapp, {'continuous': False, 'single_file': False})
        assert capsys.readouterr().out == (
                "called shared.split_up_instruments with args"
                f" {mainapp} ['aaa', 'bbb', 'xxx', 'yyy', 'xxx+yyy', 'zzz']\n"
                "called MedModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] [(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')]\n"
                "called MedModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called MedModule.prepare_print_drums with args ('xyz',)\n"
                "called ReaderApp.get_general_filename\n"
                "called MedModule.print_general_data with args (['instruments'], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called MedModule.print_drums with args ('xyz',"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called MedModule.print_instrument with args"
                f" (1, <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called MedModule.print_instrument with args"
                f" (2, <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")

    def test_build_pattern_and_playseq_data(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.build_pattern_and_playseq_data
        """
        def mock_add(*args):
            print('called shared.add_letter_if_drumsample with args', args)
            if args[0] < 2:
                return args[0] + 1, args[1], False
            return args[0] + 1, f'{args[1]} ({args[1][0]})', True
        def mock_remove(self, *args):
            print("called MedModule._remove_duplicate_patterns with args", args)
            # self.playseqs_per_inst[args[0]] = 'pattern'
        def mock_init(*args):
            print("called MedModule._init_drumpatterns_from_pattern_data with args", args)
            return 'drumpatterns'
        def mock_remove_drums(self, *args):
            print("called MedModule._remove_duplicate_drum_patterns with args", args)
            # self.playseqs_per_inst['drums'] = 'pattern'
        monkeypatch.setattr(testee.shared, 'add_letter_if_drumsample', mock_add)
        monkeypatch.setattr(testee.MedModule, '_remove_duplicate_patterns', mock_remove)
        monkeypatch.setattr(testee.MedModule, '_remove_duplicate_drum_patterns', mock_remove_drums)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._init_drumpatterns_from_pattern_data = mock_init
        testobj.samplenames = [(0, 'aaa'), (1, 'bbb')]
        nondrums = [(y + 1, x[1]) for y, x in enumerate(testobj.samplenames[:2])]
        drums = [(y + 2, x[1]) for y, x in enumerate(testobj.samplenames[2:])]
        assert testobj.build_pattern_and_playseq_data(nondrums, drums) == [(1, 'aaa'), (2, 'bbb')]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args (0, 'aaa', [])\n"
                "called MedModule._remove_duplicate_patterns with args (0,)\n"
                "called shared.add_letter_if_drumsample with args (1, 'bbb', [])\n"
                "called MedModule._remove_duplicate_patterns with args (1,)\n")
        testobj.samplenames = [(0, 'aaa'), (1, 'bbb'), (2, 'ccc'), (3, 'ddd')]
        nondrums = [(y + 1, x[1]) for y, x in enumerate(testobj.samplenames[:2])]
        drums = [(y + 2, x[1]) for y, x in enumerate(testobj.samplenames[2:])]
        assert testobj.build_pattern_and_playseq_data(nondrums, drums) == [
                (1, 'aaa'), (2, 'bbb'), (3, 'ccc (c)'), (4, 'ddd (d)')]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args"
                " (0, 'aaa', [(2, 'ccc'), (3, 'ddd')])\n"
                "called MedModule._remove_duplicate_patterns with args (0,)\n"
                "called shared.add_letter_if_drumsample with args"
                " (1, 'bbb', [(2, 'ccc'), (3, 'ddd')])\n"
                "called MedModule._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args"
                " (2, 'ccc', [(2, 'ccc'), (3, 'ddd')])\n"
                "called shared.add_letter_if_drumsample with args"
                " (3, 'ddd', [(2, 'ccc'), (3, 'ddd')])\n"
                "called MedModule._init_drumpatterns_from_pattern_data with args"
                " ([(2, 'ccc'), (3, 'ddd')],)\n"
                "called MedModule._remove_duplicate_drum_patterns with args ('drumpatterns',)\n")

    def test_remove_duplicate_patterns(self, monkeypatch, capsys):
        """unittest for MedModule.remove_duplicate_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.samplenames = [(0, 'xxx')]
        testobj._all_events = {}
        testobj.playseq = []
        testobj.songlen = 0
        testobj.pattern_data = {}
        testobj.playseqs_per_inst = testee.collections.defaultdict(list)
        testobj._remove_duplicate_patterns(0)
        assert testobj.pattern_data == {1: []}
        assert testobj.playseqs_per_inst == {}
        assert capsys.readouterr().out == ("")
        testobj._all_events = {1: {1: 'patt1', 2: 'patt3'}, 2: {1: 'patt1', 2: 'patt3'},
                               3: {1: 'patt1', 2: 'patt3'}, 4: {1: 'patt2', 2: 'patt4'},
                               5: {1: 'patt1', 2: 'patt3'}}
        testobj.playseq = [1, 2, 3, 4, 5]
        testobj.songlen = 4
        testobj._remove_duplicate_patterns(0)
        assert testobj.pattern_data == {1: ['patt1', 'patt2']}
        assert testobj.playseqs_per_inst == {1: [1, 1, 1, 2]}
        assert capsys.readouterr().out == ""
        testobj.pattern_data = {}
        testobj.playseqs_per_inst = testee.collections.defaultdict(list)
        testobj.playseq = [1, 2, 0, 4, 5]
        testobj.songlen = 4
        testobj._remove_duplicate_patterns(0)
        assert testobj.pattern_data == {1: ['patt1', 'patt2']}
        assert testobj.playseqs_per_inst == {1: [1, 1, -1, 2]}
        testobj.pattern_data = {}
        testobj.playseqs_per_inst = testee.collections.defaultdict(list)
        testobj.playseq = [1, 2, 0, 3, 5]
        testobj.songlen = 4
        testobj._remove_duplicate_patterns(0)
        assert testobj.pattern_data == {1: ['patt1', 'patt2']}
        assert testobj.playseqs_per_inst == {1: [1, 1, -1, 1]}
        assert capsys.readouterr().out == ""

    def test_init_drumpatterns_from_pattern_data(self, monkeypatch, capsys):
        """unittest for MedModule._init_drumpatterns_from_single_instrument_pattern_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.samplenames = [(0, 'aaa'), (1, 'bbb'), (2, 'xxx'), (3, 'yyy'), (4, 'xxx+yyy'),
                               (5, 'zzz')]
        testobj._all_events = {}
        assert testobj._init_drumpatterns_from_pattern_data([]) == {}
        assert capsys.readouterr().out == ""
        assert testobj._init_drumpatterns_from_pattern_data(
            [(3, 'x'), (4, 'y'), (5, 'xy'), (6, 'z')]) == {}
        assert capsys.readouterr().out == ""
        testobj._all_events = {1: {4: {'len': 2, 1: [1, 3]}, 5: {'len': 1, 1: [2, 4]}}}
        assert testobj._init_drumpatterns_from_pattern_data(
            [(3, 'x'), (4, 'y'), (5, 'xy'), (6, 'z')]) == {
                    1: {'len': [('y', 2), ('x', 1), ('y', 1)], 'x': [2, 4], 'y': [1, 2, 3, 4]}}
        assert capsys.readouterr().out == ""

    def test_remove_duplicate_drum_patterns(self, monkeypatch, capsys):
        """unittest for MedModule.remove_duplicate_drum_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {'drums': ''}
        testobj.playseq = [1, 2, 3]
        testobj.songlen = 2
        testobj.playseqs_per_inst = {'drums': []}
        drumpatterns = {1: {'len': [('y', 2), ('x', 1), ('y', 1)], 'x': [2, 4], 'y': [1, 2, 3, 4]}}
        testobj._remove_duplicate_drum_patterns(drumpatterns)
        assert testobj.pattern_data['drums'] == [{'len': 2, 'x': [2, 4], 'y': [1, 2, 3, 4]}]
        assert testobj.playseqs_per_inst['drums'] == [1, -1]
        assert capsys.readouterr().out == "ongelijke lengtes in pattern 1: [2, 1, 1]\n"
        testobj.playseqs_per_inst = {'drums': []}
        drumpatterns = {1: {'len': [('y', 1), ('x', 1), ('y', 2)], 'x': [2, 4], 'y': [1, 2, 3, 4]}}
        testobj._remove_duplicate_drum_patterns(drumpatterns)
        assert testobj.pattern_data['drums'] == [{'len': 1, 'x': [2, 4], 'y': [1, 2, 3, 4]}]
        assert testobj.playseqs_per_inst['drums'] == [1, -1]
        assert capsys.readouterr().out == "ongelijke lengtes in pattern 1: [1, 1, 2]\n"
        testobj.playseq = []
        testobj.playseqs_per_inst = {'drums': []}
        drumpatterns = {1: {'len': [('y', 1), ('x', 1), ('y', 1)], 'x': [2, 4], 'y': [1, 2, 3, 4]}}
        testobj._remove_duplicate_drum_patterns(drumpatterns)
        assert testobj.pattern_data['drums'] == [{'len': 1, 'x': [2, 4], 'y': [1, 2, 3, 4]}]
        assert testobj.playseqs_per_inst['drums'] == []
        assert capsys.readouterr().out == ""

    def test_prepare_print_drums(self, monkeypatch, capsys):
        """unittest for MedModule.prepare_print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.playseqs_per_inst = {'drums': []}
        testobj.all_pattern_lengths = []
        testobj.pattern_data = {'drums': {}}
        testobj.prepare_print_drums('')
        assert testobj.all_drum_tracks == {}
        assert capsys.readouterr().out == ""
        testobj.playseqs_per_inst = {'drums': [1, 2, -1, 3]}
        testobj.all_pattern_lengths = [4, 4, 4]
        testobj.pattern_data = {'drums': {0: {'len': 4, 'x': [0, 2], 'y': [3]},
                                          1: {'len': 4, 'x': [], 'y': [1, 3]},
                                          2: {'len': 4, 'x': [0, 1, 2, 3], 'y': []}}}
        testobj.prepare_print_drums('')
        assert testobj.all_drum_tracks == {}
        assert capsys.readouterr().out == ""
        testobj.prepare_print_drums('xy')
        assert testobj.all_drum_tracks == {
            'x': ['x', '.', 'x', '.', '.', '.', '.', '.', '.', '.', '.', '.', 'x', 'x', 'x', 'x'],
            'y': ['.', '.', '.', 'y', '.', 'y', '.', 'y', '.', '.', '.', '.', '.', '.', '.', '.']}
        assert capsys.readouterr().out == ""

    def test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for MedModule.prepare_print_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.all_pattern_lengths = [4, 4, 4]
        testobj.pattern_data = {}
        testobj.playseqs_per_inst = {}
        instlist = ['aaa', 'bbb']
        testobj.prepare_print_instruments([])
        assert testobj.all_note_tracks == {}
        assert testobj.all_notes == {}
        assert capsys.readouterr().out == ("")
        testobj.pattern_data = {1: {}, 2: {}}
        testobj.playseqs_per_inst = {1: [], 2: []}
        testobj.prepare_print_instruments([(1, 0), (2, 1)])
        assert testobj.all_note_tracks == {}
        assert testobj.all_notes == {0: [], 1: []}
        assert capsys.readouterr().out == ""
        testobj.playseqs_per_inst = {1: [1, 2, -1, 3], 2: [-1, 1, 2, 3]}
        # testobj.pattern_data = {1: {0: {'len': 4, 12: [0, 2], 16: [3]},
        #                             1: {'len': 4, 12: [], 16: [1, 3]},
        #                             2: {'len': 4, 12: [0, 1, 2, 3], 16: []}},
        #                         2: {0: {'len': 4, 12: [0, 2], 16: [3]},
        #                             1: {'len': 4, 12: [], 16: [1, 3]},
        #                             2: {'len': 4, 12: [0, 1, 2, 3], 16: []}}}
        testobj.pattern_data = {1: [{'len': 4, 12: [0, 2], 16: [3]},
                                    {'len': 4, 12: [], 16: [1, 3]},
                                    {'len': 4, 12: [0, 1, 2, 3], 16: []}],
                                2: [{'len': 4, 12: [0, 2], 16: [3]},
                                    {'len': 4, 12: [], 16: [1, 3]},
                                    {'len': 4, 12: [0, 1, 2, 3], 16: []}]}
        testobj.prepare_print_instruments([(1, 0), (2, 1)])
        assert testobj.all_note_tracks == {
                0: {16: ['...', '...', '...', 'D#4', '...', 'D#4', '...', 'D#4',
                         '...', '...', '...', '...', '...', '...', '...', '...'],
                    12: ['B 3', '...', 'B 3', '...', '...', '...', '...', '...',
                         '...', '...', '...', '...', 'B 3', 'B 3', 'B 3', 'B 3']},
                1: {16: ['...', '...', '...', '...', '...', '...', '...', 'D#4',
                         '...', 'D#4', '...', 'D#4', '...', '...', '...', '...'],
                    12: ['...', '...', '...', '...', 'B 3', '...', 'B 3', '...',
                         '...', '...', '...', '...', 'B 3', 'B 3', 'B 3', 'B 3']}}
        assert testobj.all_notes == {0: [16, 12], 1: [16, 12]}
        assert capsys.readouterr().out == ""

    def test_print_general_data(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.print_general_data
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
        testobj.songdesc = 'yyy'
        testobj.playseq = [1, 2, 3, 4]
        testobj.playseqs_per_inst = {0: 'pattern', 1: 'pattern', 2: []}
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
        testobj.playseqs_per_inst = {0: 'pattern', 1: [], 'drums': 'pattern'}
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
        """unittest for MedModule.print_drums
        """
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {'drums':  [{'len': 4, 'x': [0, 1], 'y': [0, 1, 2, 3]},
                                           {'len': 4, 'x': [0, 2], 'y': [0, 1, 2, 3]}]}
        testobj.print_drums('xy')
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ""
        with outfile.open('w') as out:
            testobj.print_drums('xy', _out=out)
        assert outfile.read_text() == ("pattern  1:\n"
                                       "            xx..\n"
                                       "            yyyy\n\n"
                                       "pattern  2:\n"
                                       "            x.x.\n"
                                       "            yyyy\n\n")
        assert capsys.readouterr().out == ""

    def test_print_instrument(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.print_instrument
        """
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {1: []}
        testobj.print_instrument(1)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ""
        testobj.pattern_data = {1: [{'len': 4}]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, _out=out)
        assert capsys.readouterr().out == ""
        testobj.pattern_data = {1: [{'len': 4, 1: []}]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, _out=out)
        assert capsys.readouterr().out == ""
        testobj.pattern_data = {1: [{'len': 4, 1: [0, 2], 2: [1, 3]},
                                    {'len': 4, 1: [1, 2], 3: [0, 3]}],
                                2: [{'len': 4, 1: [0, 2], 2: [1, 3]},
                                    {'len': 4, 1: [1, 2], 3: [0, 3]}]}
        with outfile.open('w') as out:
            testobj.print_instrument(2, _out=out)
        assert outfile.read_text() == ("pattern  1:\n"
                                       "            ... C#3 ... C#3\n"
                                       "            C 3 ... C 3 ...\n\n"
                                       "pattern  2:\n"
                                       "            D 3 ... ... D 3\n"
                                       "            ... C 3 C 3 ...\n\n")
        assert capsys.readouterr().out == ""

    def test_print_drums_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.print_drums_full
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
        testobj.all_pattern_lengths = []
        testobj.all_drum_tracks = []
        testobj.print_drums_full(printseq, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ''
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, _out=out)
        assert outfile.read_text() == ''
        assert capsys.readouterr().out == ("")
        testobj.all_pattern_lengths = [3, 3, 3]
        testobj.all_drum_tracks = {'x': [], 'y': []}
        opts = {'max_events': 4, 'short_format': True, 'crop_empty': False}
        with outfile.open('w') as out:
            testobj.print_drums_full('', opts, _out=out)
        assert outfile.read_text() == ".\n\n.\n\n"
        assert capsys.readouterr().out == ""
        # with outfile.open('w') as out:
        #     testobj.print_drums_full(printseq, opts, _out=out)
        # assert outfile.read_text() == ".\n\n.\n\n"
        # assert capsys.readouterr().out == (
        #         "called shared.print_or_crop with args ('', '........', True)\n"
        #         "called shared.print_or_crop with args ('', '........', True)\n"
        #         "called shared.print_or_crop with args ('', '.', True)\n"
        #         "called shared.print_or_crop with args ('', '.', True)\n")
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
        """unittest for MedModule.print_instrument_full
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
        testobj.all_pattern_lengths = []
        testobj.all_note_tracks = {}
        testobj.all_notes = {}
        opts = {'max_events': 4, 'crop_empty': False}
        sample = 'xxx'
        testobj.print_instrument_full(sample, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ("")
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == ("")
        assert capsys.readouterr().out == ("")
        testobj.all_pattern_lengths = [4, 4, 4, 4]
        testobj.all_note_tracks = {'xxx': {}, 'yyy': {} }
        testobj.all_notes = {'xxx': [], 'yyy': []}
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, _out=out)
        assert outfile.read_text() == "...\n\n...\n\n...\n\n...\n\n"
        assert capsys.readouterr().out == ("")

        testobj.all_note_tracks = {
                'xxx': {16: ['...', '...', '...', 'D#4', '...', 'D#4', '...', 'D#4',
                             '...', '...', '...', '...', '...', '...', '...', '...'],
                        12: ['B 3', '...', 'B 3', '...', '...', '...', '...', '...',
                             '...', '...', '...', '...', 'B 3', 'B 3', 'B 3', 'B 3']},
                'yyy': {16: ['...', '...', '...', '...', '...', '...', '...', 'D#4',
                             '...', 'D#4', '...', 'D#4', '...', '...', '...', '...'],
                        12: ['...', '...', '...', '...', 'B 3', '...', 'B 3', '...',
                             '...', '...', '...', '...', 'B 3', 'B 3', 'B 3', 'B 3']}}
        testobj.all_notes = {'xxx': [16, 12], 'yyy': [16, 12]}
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
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', True,"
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
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

    def test_print_all_instruments_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MedModule.print_all_instruments_full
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
        testobj.all_pattern_lengths = []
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
            testobj.print_all_instruments_full(instlist, printseq, opts, _out=out)
        assert outfile.read_text() == ("")
        assert capsys.readouterr().out == ("")
        testobj.all_pattern_lengths = [3, 3, 3]
        testobj.all_drum_tracks = {'x': [], 'y': []}
        testobj.all_note_tracks = {'xxx': {}, 'yyy': {} }
        testobj.all_notes = {'xxx': [], 'yyy': []}
        opts['short_format'] = True
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, _out=out)
        assert outfile.read_text() == ("xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n\n\n"
                                       "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n\n\n"
                                       "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        testobj.all_drum_tracks = {'x': ['x', ' ', 'x', 'x', ' ', 'x', ' ', 'x', ' '],
                                   'y': [' ', 'y', ' ', 'y', ' ', 'y', ' ', 'y', 'y']}
        testobj.all_note_tracks = {
                'xxx': {16: ['...', '...', '...', 'D#4', '...', 'D#4', '...', 'D#4', '...'],
                        12: ['B 3', '...', 'B 3', '...', '...', '...', 'B 3', 'B 3', 'B 3']},
                'yyy': {16: ['...', 'D#4', '...', '...', '...', '...', 'D#4', '...', 'D#4'],
                        12: ['B 3', 'B 3', '...', 'B 3', 'B 3', '...' '...', '...', '...',]}}
        testobj.all_notes = {'xxx': [16, 12], 'yyy': [16, 12]}
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, _out=out)
        assert outfile.read_text() == ("xxx:\n\nyyy:\n\ndrums:\n\n\n"
                                       "xxx:\n\nyyy:\n\ndrums:\n\n\n"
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
                "called shared.print_or_crop with args ('B 3 ...... ... ...', '... ... ... ...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' x x', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' y y', '....', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        opts['short_format'] = False
        opts['crop_empty'] = True
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, _out=out)
        assert outfile.read_text() == ("xxx:\n\nyyy:\n\ndrums:\n\n\n"
                                       "xxx:\n\nyyy:\n\ndrums:\n\n\n"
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
                "called shared.print_or_crop with args ('B 3 ...... ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    x       x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, _out=out)
        assert outfile.read_text() == ("xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n   .\n\n\n"
                                       "xxx:\n   ...\n\nyyy:\n   ...\n\ndrums:\n   .\n\n\n"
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
                "called shared.print_or_crop with args ('B 3 ...... ... ...', '... ... ... ...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    x       x', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('    y       y', '.   .   .   .', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")


def test_get_note_name(monkeypatch, capsys):
    """unittest for medreader.get_note_name
    """
    orig_get = testee.shared.get_note_name
    def mock_get(*args):
        print('called shared.get_note_name with args', args)
        return orig_get(*args)
    monkeypatch.setattr(testee.shared, 'get_note_name', mock_get)
    assert testee.get_note_name(0) == "..."
    assert capsys.readouterr().out == ("")
    assert testee.get_note_name(1) == "C#3"
    assert capsys.readouterr().out == ("called shared.get_note_name with args (37,)\n")
    assert testee.get_note_name(2) == "D 3"
    assert capsys.readouterr().out == ("called shared.get_note_name with args (38,)\n")
    assert testee.get_note_name(12) == "C 4"
    assert capsys.readouterr().out == ("called shared.get_note_name with args (48,)\n")


def test_mmd0_decode():
    """unittest for medreader.mmd0_decode
    """
    assert testee.mmd0_decode([0x00, 0x00, 0x00]) == (0, 0, 0, 0)
    assert testee.mmd0_decode([0x01, 0x00, 0x10]) == (1, 0, 0, 16)
    assert testee.mmd0_decode([0x00, 0x01, 0x01]) == (0, 0, 1, 1)
    assert testee.mmd0_decode([0x01, 0x01, 0x11]) == (1, 0, 1, 17)
    assert testee.mmd0_decode([0xFF, 0xFF, 0xFF]) == (63, 63, 15, 255)
    assert testee.mmd0_decode([0x40, 0x10, 0xFF]) == (0, 17, 0, 255)
    assert testee.mmd0_decode([0xC1, 0x0F, 0xFF]) == (1, 48, 15, 255)
    assert testee.mmd0_decode([0x4F, 0x20, 0xFF]) == (15, 18, 0, 255)
    assert testee.mmd0_decode([0xD0, 0x3F, 0xFF]) == (16, 51, 15, 255)


def test_mmd1_decode():
    """unittest for medreader.mmd1_decode
    """
    assert testee.mmd1_decode([0x00, 0x00, 0x00, 0x00]) == (0, 0, 0, 0)
    assert testee.mmd1_decode([0x80, 0x40, 0x01, 0x01]) == (0, 0, 1, 1)
    assert testee.mmd1_decode([0x81, 0x41, 0x10, 0x10]) == (1, 1, 16, 16)
    assert testee.mmd1_decode([0xFF, 0xFF, 0xFF, 0xFF]) == (127, 63, 255, 255)


def test_read_pointer():
    """unittest for medreader.read_pointer
    """
    assert testee.read_pointer(io.BytesIO(b"\x00\x00\x00\x00\xFF\xFF\xFF\xFF")) == 0
    assert testee.read_pointer(io.BytesIO(b"\x00\x00\x00\x0F\xFF\xFF\xFF\xFF")) == 15
    assert testee.read_pointer(io.BytesIO(b"\x00\x00\x0F\x0F\xFF\xFF\xFF\xFF")) == 3855
    assert testee.read_pointer(io.BytesIO(b"\x00\x0F\x0F\x00\xFF\xFF\xFF\xFF")) == 986880
    assert testee.read_pointer(io.BytesIO(b"\x0F\x0F\x00\x00\xFF\xFF\xFF\xFF")) == 252641280
    assert testee.read_pointer(io.BytesIO(b"\x0F\x0F\x0F\x00\xFF\xFF\xFF\xFF")) == 252645120
    assert testee.read_pointer(io.BytesIO(b"\x00\x0F\x0F\x0F\xFF\xFF\xFF\xFF")) == 986895
    assert testee.read_pointer(io.BytesIO(b"\x0F\x0F\x0F\x0F\xFF\xFF\xFF\xFF")) == 252645135


def test_read_string():
    """unittest for medreader.read_string
    """
    assert testee.read_string(io.BytesIO(b'Arargh'), 1) == "A"
    assert testee.read_string(io.BytesIO(b'Arargh'), 2) == "Ar"
    assert testee.read_string(io.BytesIO(b'Arargh'), 3) == "Ara"
    assert testee.read_string(io.BytesIO(b'Arargh'), 4) == "Arar"
    assert testee.read_string(io.BytesIO(b'Arargh'), 5) == "Ararg"
    assert testee.read_string(io.BytesIO(b'Arargh'), 6) == "Arargh"

"""unittests for ./readerapp/xmreader.py
"""
import io
import types
import pytest
from readerapp import xmreader as testee


class TestExtModule:
    """unittests for xmreader.ExtModule
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for xmreader.ExtModule object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called ExtModule.__init__ with args', args)
        monkeypatch.setattr(testee.ExtModule, '__init__', mock_init)
        testobj = testee.ExtModule()
        assert capsys.readouterr().out == 'called ExtModule.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.__init__
        """
        def mock_read(self, *args):
            print('called ExtModule.read with args', args)
            self.instruments = {1: 'xxx', 2: 'yyy'}
            return ['patt', 'list'], 'patt_map', 'patt_data'
        def mock_reorder(self, *args):
            print('called ExtModule._reorder_patterns with args', args)
            return 'reordered_map', {'patt': [1], 'list': [2, 3]}
        def mock_remap(self, *args):
            print('called ExtModule._remap_pattern with args', args)
            return 'pattern_data', {1: True, 2: False}
        monkeypatch.setattr(testee.ExtModule, 'read', mock_read)
        monkeypatch.setattr(testee.ExtModule, '_reorder_patterns', mock_reorder)
        monkeypatch.setattr(testee.ExtModule, '_remap_patterns', mock_remap)
        file = tmp_path / 'testfile'
        file.touch()
        filename = str(file)
        testobj = testee.ExtModule(filename)
        assert testobj.filename == filename
        assert testobj.instruments == {1: 'xxx', 2: 'yyy'}
        assert testobj.pattern_lengths == []
        assert testobj.patterns_per_inst == {}
        assert testobj.playseq_per_inst == {}
        assert testobj.pattern_map == 'reordered_map'
        assert testobj.pattern_list == [1, 2, 3]
        assert testobj.pattern_data == 'pattern_data'
        assert testobj.samplenames == [(1, 'x')]
        assert testobj.nondrums == ['x']
        assert testobj.drums == []
        assert capsys.readouterr().out == (
                f"called ExtModule.read with args (<_io.BufferedReader name='{filename}'>,)\n"
                "called ExtModule._reorder_patterns with args ('patt_map', 'patt_data')\n"
                "called ExtModule._remap_pattern with args ('patt_data', 'reordered_map')\n")

    def test_reorder_patterns(self, monkeypatch, capsys):
        """unittest for ExtModule._reorder_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._reorder_patterns({}, []) == ({}, {})
        assert capsys.readouterr().out == ''
        raw_pattern_data = {10: 'patt1', 20: 'patt2', 30: 'patt3', 25: 'patt4'}
        original_pattern_map = {10: 2, 25: 3, 30: 4}
        result = testobj._reorder_patterns(original_pattern_map, raw_pattern_data)
        assert result[0] == {10: 1, 20: 2, 25: 3, 30: 4}
        assert result[1] == {2: [1, 2], 3: [3], 4: [4]}
        assert capsys.readouterr().out == ''

    def test_remap_patterns(self, monkeypatch, capsys):
        """unittest for ExtModule._reorder_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._remap_patterns({}, {}) == ({}, {})
        assert capsys.readouterr().out == ""
        raw_pattern_data = {10: [[[1, 2, 3, 4], [0, 0, 0, 0], [4, 3, 2, 1]]], 20: [],
                            25: [[], [], []], 30: [[[0, 0, 0]]]}
        pattern_map = {10: 1, 20: 2, 25: 3, 30: 4}
        result = testobj._remap_patterns(raw_pattern_data, pattern_map)
        assert result[0] == {1: {2: {1: [0], 'len': 1}, 3: {4: [0], 'len': 1}},
                             2: {0: {0: [], 'len': 0}},
                             3: {0: {0: [], 'len': 3}}, 4: {0: {0: [], 'len': 1}}}
        assert result[1] == {2: True, 3: True}
        assert capsys.readouterr().out == ""

    def test_read(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.read
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockXm:
            "stub"
            def __init__(self):
                self._headcount = 0
            def seek(self, number):
                print(f'called _xm.seek with arg {number}')
                self._number = number
            def tell(self):
                print(f'called _xm.tell')
                return self._number
            def read(self, number):
                print(f'called _xm.read with arg {number}')
                self._headcount += 1
                datasize = 99 if self._headcount < 2 else 0
                return [32, 0, 8, datasize]
        def mock_read(*args):
            print("called ExtModule._read_module_header with args", args)
            return 10, (4, 3, 2), ['pattern', 'table', '...']
        def mock_decode(*args):
             print("called ExtModule._decode_next_event with args", args)
             return 'row data', 'end pattern'
        def mock_read_i(*args):
            print("called ExtModule._read_instrument_data with args", args)
            return 20, 1, 5
        def mock_read_s(*args):
            print("called ExtModule._read_sample_info with args", args)
            return [['sample.sam']], 99
        testobj = self.setup_testobj(monkeypatch, capsys)
        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        testobj._read_module_header = mock_read
        testobj._decode_next_event = mock_decode
        testobj._read_instrument_data = mock_read_i
        testobj._read_sample_info = mock_read_s
        _xm = MockXm()
        testobj.songlen = 2
        testobj.instruments = {1: [''], 2: ['x']}
        result = testobj.read(_xm)
        assert result[0] == ['pattern', 'table']
        assert result[1] == {102: 0, 233: 1, 265: 2}
        assert result[2] == {102: [4 * ['row data']], 233: [], 265: []}
        assert testobj.instruments == {1: ['sample', [['sample.sam']]], 2: ['x', [['sample.sam']]]}
        assert capsys.readouterr().out == (
                f"called ExtModule._read_module_header with args ({_xm},)\n"
                "called _xm.seek with arg 70\n"
                "called _xm.read with arg 9\n"
                "called struct.unpack with args ('<LBHH', [32, 0, 8, 99])\n"
                "called _xm.seek with arg 102\n"
                f"called ExtModule._decode_next_event with args ({_xm},)\n"
                f"called ExtModule._decode_next_event with args ({_xm},)\n"
                f"called ExtModule._decode_next_event with args ({_xm},)\n"
                f"called ExtModule._decode_next_event with args ({_xm},)\n"
                "called _xm.seek with arg 201\n"
                "called _xm.read with arg 9\n"
                "called struct.unpack with args ('<LBHH', [32, 0, 8, 0])\n"
                "called _xm.seek with arg 233\n"
                "called _xm.seek with arg 233\n"
                "called _xm.read with arg 9\n"
                "called struct.unpack with args ('<LBHH', [32, 0, 8, 0])\n"
                "called _xm.seek with arg 265\n"
                f"called ExtModule._read_instrument_data with args ({_xm}, 0, 265)\n"
                "called _xm.seek with arg 285\n"
                f"called ExtModule._read_sample_info with args ({_xm}, 1, 5)\n"
                f"called ExtModule._read_instrument_data with args ({_xm}, 1, 384)\n"
                "called _xm.seek with arg 404\n"
                f"called ExtModule._read_sample_info with args ({_xm}, 1, 5)\n")
        # 115->128  data_size niet > 0
        # 117-103   rownum veelvoud van shared.max_lines
        # 126->115  endpattern niet op laatste regel

    def test_read_module_header(self, monkeypatch, capsys):
        """unittest for ExtModule._read_module_header
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockXm:
            "stub"
            def seek(self, number):
                print(f'called _xm.seek with arg {number}')
            def read(self, number):
                print(f'called _xm.read with arg {number}')
                if number == 20:
                    return ['hdrsize', 'songlen', 'restart', 'chncnt', 'pattcnt', 'instcnt',
                            'flags', 'tempo', 'BPM']
                elif number == 256:
                    return 'pattern table'
                else:
                    return number
        def mock_reads(*args):
            print('called read_string with args', args)
            return 'xxx'
        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        monkeypatch.setattr(testee, 'read_string', mock_reads)
        _xm = MockXm()
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._read_module_header(_xm) == ('hdrsize', ['chncnt', 'pattcnt', 'instcnt'],
                                                    'pattern table')
        assert testobj.songlen == 'songlen'
        assert capsys.readouterr().out == (
                f"called read_string with args ({_xm}, 17)\n"
                f"called read_string with args ({_xm}, 20)\n"
                "called _xm.read with arg 1\n"
                "called struct.unpack with args ('B', 1)\n"
                f"called read_string with args ({_xm}, 20)\n"
                "called _xm.read with arg 2\n"
                "called struct.unpack with args ('BB', 2)\n"
                "called _xm.read with arg 20\n"
                "called struct.unpack with args ('<L8H', ['hdrsize', 'songlen', 'restart',"
                " 'chncnt', 'pattcnt', 'instcnt', 'flags', 'tempo', 'BPM'])\n"
                "called _xm.read with arg 256\n"
                "called struct.unpack with args ('256B', 'pattern table')\n")

    def test_decode_next_event(self, monkeypatch, capsys):
        """unittest for ExtModule._decode_next_event
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockXm:
            "stub"
            def __init__(self):
                self._counter = 0
            def seek(self, number):
                print(f'called _xm.seek with arg {number}')
            def read(self, number):
                print(f'called _xm.read with arg {number}')
                self._counter += 1
                return [self._counter]
        def mock_read(self, number):
            print(f'called _xm.read with arg {number}')
            self._counter += 1
            if self._counter == 1:
                return [0x81]
            return [1]
        def mock_read_2(self, number):
            print(f'called _xm.read with arg {number}')
            self._counter += 1
            if self._counter == 1:
                return [0x82]
            return [2]
        def mock_read_3(self, number):
            print(f'called _xm.read with arg {number}')
            self._counter += 1
            if self._counter == 1:
                return [0x84]
            return [3]
        def mock_read_4(self, number):
            print(f'called _xm.read with arg {number}')
            self._counter += 1
            if self._counter == 1:
                return [0x88]
            return [4]
        def mock_read_5(self, number):
            print(f'called _xm.read with arg {number}')
            self._counter += 1
            if self._counter == 1:
                return [0x90]
            return [5]
        def mock_read_6(self, number):
            print(f'called _xm.read with arg {number}')
            self._counter += 1
            if self._counter == 4:
                return [0x0D]
            return [self._counter]

        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        _xm = MockXm()
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._decode_next_event(_xm) == ((1, 2, 3, 4, 5), False)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [1])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [2])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [3])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [4])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [5])\n")
        monkeypatch.setattr(MockXm, 'read', mock_read)
        _xm._counter = 0
        assert testobj._decode_next_event(_xm) == ((1, 0, 0, 0, 0), False)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [129])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [1])\n")
        monkeypatch.setattr(MockXm, 'read', mock_read_2)
        _xm._counter = 0
        assert testobj._decode_next_event(_xm) == ((0, 2, 0, 0, 0), False)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [130])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [2])\n")
        monkeypatch.setattr(MockXm, 'read', mock_read_3)
        _xm._counter = 0
        assert testobj._decode_next_event(_xm) == ((0, 0, 3, 0, 0), False)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [132])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [3])\n")
        monkeypatch.setattr(MockXm, 'read', mock_read_4)
        _xm._counter = 0
        assert testobj._decode_next_event(_xm) == ((0, 0, 0, 4, 0), False)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [136])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [4])\n")
        monkeypatch.setattr(MockXm, 'read', mock_read_5)
        _xm._counter = 0
        assert testobj._decode_next_event(_xm) == ((0, 0, 0, 0, 5), False)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [144])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [5])\n")
        monkeypatch.setattr(MockXm, 'read', mock_read_6)
        _xm._counter = 0
        assert testobj._decode_next_event(_xm) == ((1, 2, 3, 13, 5), True)
        assert capsys.readouterr().out == ("called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [1])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [2])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [3])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [13])\n"
                                           "called _xm.read with arg 1\n"
                                           "called struct.unpack with args ('B', [5])\n")

    def test_read_instrument_data(self, monkeypatch, capsys):
        """unittest for ExtModule._read_instrument_data
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockXm:
            "stub"
            def seek(self, number):
                print(f'called _xm.seek with arg {number}')
            def read(self, number):
                print(f'called _xm.read with arg {number}')
                return [f'{number} bytes']
        def mock_reads(*args):
            print('called read_string with args', args)
            return 'xxx'
        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        monkeypatch.setattr(testee, 'read_string', mock_reads)
        _xm = MockXm()
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {}
        assert testobj._read_instrument_data(_xm, 1, 'inst_start') == ('4 bytes', '2 bytes',
                                                                       '4 bytes')
        assert testobj.instruments == {2: ['xxx', 'inst_start']}
        assert capsys.readouterr().out == (
                "called _xm.seek with arg inst_start\n"
                "called _xm.read with arg 4\n"
                "called struct.unpack with args ('<L', ['4 bytes'])\n"
                f"called read_string with args ({_xm}, 22)\n"
                "called _xm.read with arg 1\n"
                "called struct.unpack with args ('B', ['1 bytes'])\n"
                "called _xm.read with arg 2\n"
                "called struct.unpack with args ('<H', ['2 bytes'])\n"
                "called _xm.read with arg 4\n"
                "called struct.unpack with args ('<L', ['4 bytes'])\n")

    def test_read_sample_info(self, monkeypatch, capsys):
        """unittest for ExtModule._read_sample_info
        """
        def mock_unpack(*args):
            print('called struct.unpack with args', args)
            return args[1]
        class MockXm:
            "stub"
            def seek(self, number):
                print(f'called _xm.seek with arg {number}')
            def read(self, number):
                print(f'called _xm.read with arg {number}')
                return [1, 2, 3, 4, 5, 6, 7, 8, 9]
        def mock_reads(*args):
            print('called read_string with args', args)
            return 'xxx'
        monkeypatch.setattr(testee.struct, 'unpack', mock_unpack)
        monkeypatch.setattr(testee, 'read_string', mock_reads)
        _xm = MockXm()
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._read_sample_info(_xm, 2, 5) == ([('xxx', 1), ('xxx', 1)], 12)
        assert capsys.readouterr().out == (
                "called _xm.read with arg 18\n"
                "called struct.unpack with args ('<LLLBBBBBB', [1, 2, 3, 4, 5, 6, 7, 8, 9])\n"
                f"called read_string with args ({_xm}, 22)\n"
                "called _xm.read with arg 18\n"
                "called struct.unpack with args ('<LLLBBBBBB', [1, 2, 3, 4, 5, 6, 7, 8, 9])\n"
                f"called read_string with args ({_xm}, 22)\n")

    def test_process(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.process
        """
        class MockMod:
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
                print(f'called ReaderApp.get_instrument_filename with arg {name}')
                return str(tmp_path / f'{name}file')
        def mock_split(*args, **kwargs):
            print('called shared.split_up_instruments with args', *args)
            return [], [(1, 'aaa'), (2, 'bbb')], ''
        def mock_split_2(*args, **kwargs):
            print('called shared.split_up_instruments with args', *args)
            return ([(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')],
                    [(1, 'aaa'), (2, 'bbb')], 'xyz')
        def mock_build(*args, **kwargs):
            print('called ExtModule.build_pattern_and_playseq_data with args', *args)
            return ['instruments'], ['warnings']
        def mock_print_gen(*args, **kwargs):
            print('called ExtModule.print_general_data with args', args, kwargs)
        def mock_print_prep_inst(*args):
            print('called ExtModule.prepare_print_instruments with args', args)
        def mock_print_prep_drums(*args):
            print('called ExtModule.prepare_print_drums with args', args)
        def mock_print_drums(*args):
            print('called ExtModule.print_drums with args', args)
        def mock_print_drums_full(*args):
            print('called ExtModule.print_drums_full with args', args)
        def mock_print_inst(*args):
            print('called ExtModule.print_instrument with args', args)
        def mock_print_inst_full(*args):
            print('called ExtModule.print_instrument_full with args', args)
        def mock_print_all_full(*args, **kwargs):
            print('called ExtModule.print_all_instruments_full with args', args, kwargs)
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
        mainapp = MockMod()
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb')]
        testobj.process(mainapp, {'continuous': False, 'single_file': True})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp} ['aaa', 'bbb']\n"
                "called ExtModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] []\n"
                "called ExtModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ExtModule.prepare_print_drums with args ('',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ExtModule.print_general_data with args"
                " (['instruments'], ['warnings'], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_general_filename\n"
                "called ExtModule.print_all_instruments_full with args"
                " ([(1, 'aaa'), (2, 'bbb')], '', {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        testobj.process(mainapp, {'continuous': True, 'single_file': False})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp} ['aaa', 'bbb']\n"
                "called ExtModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] []\n"
                "called ExtModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ExtModule.prepare_print_drums with args ('',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ExtModule.print_general_data with args"
                " (['instruments'], ['warnings'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg aaa\n"
                "called ExtModule.print_instrument_full with args"
                # " ('aaa', {'continuous': True, 'single_file': False},"
                " (1, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg bbb\n"
                "called ExtModule.print_instrument_full with args"
                # " ('bbb', {'continuous': True, 'single_file': False},"
                " (2, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb'), (3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'),
                               (6, 'zzz')]
        monkeypatch.setattr(testee.shared, 'split_up_instruments', mock_split_2)
        testobj.process(mainapp, {'continuous': True, 'single_file': False})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp}"
                " ['aaa', 'bbb', 'xxx', 'yyy', 'xxx+yyy', 'zzz']\n"
                "called ExtModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] [(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')]\n"
                "called ExtModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ExtModule.prepare_print_drums with args ('xyz',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ExtModule.print_general_data with args"
                " (['instruments'], ['warnings'], True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called ExtModule.print_drums_full with args"
                " ('xyz', {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg aaa\n"
                "called ExtModule.print_instrument_full with args"
                # " ('aaa', {'continuous': True, 'single_file': False},"
                " (1, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg bbb\n"
                "called ExtModule.print_instrument_full with args"
                # " ('bbb', {'continuous': True, 'single_file': False},"
                " (2, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")
        testobj.process(mainapp, {'continuous': False, 'single_file': False})
        assert capsys.readouterr().out == (
                f"called shared.split_up_instruments with args {mainapp}"
                " ['aaa', 'bbb', 'xxx', 'yyy', 'xxx+yyy', 'zzz']\n"
                "called ExtModule.build_pattern_and_playseq_data with args"
                " [(1, 'aaa'), (2, 'bbb')] [(3, 'xxx'), (4, 'yyy'), (5, 'xxx+yyy'), (6, 'zzz')]\n"
                "called ExtModule.prepare_print_instruments with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called ExtModule.prepare_print_drums with args ('xyz',)\n"
                "called ReaderApp.get_general_filename\n"
                "called ExtModule.print_general_data with args"
                " (['instruments'], ['warnings'], False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_drums_filename\n"
                "called ExtModule.print_drums with args ('xyz',"
                f" <_io.TextIOWrapper name='{tmp_path}/drumsfile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg aaa\n"
                "called ExtModule.print_instrument with args"
                f" (1, <_io.TextIOWrapper name='{tmp_path}/aaafile' mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg bbb\n"
                "called ExtModule.print_instrument with args"
                f" (2, <_io.TextIOWrapper name='{tmp_path}/bbbfile' mode='w' encoding='UTF-8'>)\n")

    def test_build_pattern_and_playseq_data(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.build_pattern_and_playseq_data
        """
        def mock_add(*args):
            print('called shared.add_letter_if_drumsample with args', args)
            if args[1] not in [y for x, y in args[2]]:
                return args[0] + 1, args[1], False
            return args[0] + 1, f'{args[1]} ({args[1][0]})', True
        def mock_remove(*args):
            print('called ExtModule._remove_duplicate_patterns with args', args)
        def mock_remove_2(*args):
            print('called ExtModule._remove_duplicate_drum_patterns with args', args)
        # def mock_init(*args):
        #     print('called ExtModule._init_drumpatterns_from_single_instrument_pattern_data'
        #           ' with args', args)
        #     return ['singleinst', 'patterndata']
        # def mock_extend(*args):
        #     print('called ExtModule._extend_drumpatterns_from_multi_instrument_pattern_data'
        #           ' with args', args)
        #     return ['complete', 'patterndata']
        def mock_reorg(*args):
            print('called ExtModule._reorg_drumpatterns with args', args)
            return ['complete', 'patterndata']
        def mock_get():
            print('called ExtModule._get_pattlens_from_playseqs')
            return [], []
        def mock_get_2():
            print('called ExtModule._get_pattlens_from_playseqs')
            return [1, 2], ['xxx', 'yyy']
        monkeypatch.setattr(testee.shared, 'add_letter_if_drumsample', mock_add)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._remove_duplicate_patterns = mock_remove
        testobj._remove_duplicate_drum_patterns = mock_remove_2
        testobj._get_pattlens_from_playseqs = mock_get
        # testobj._init_drumpatterns_from_single_instrument_pattern_data = mock_init
        # testobj._extend_drumpatterns_from_multi_instrument_pattern_data = mock_extend
        testobj._reorg_drumpatterns = mock_reorg
        testobj.samplenames = []
        assert testobj.build_pattern_and_playseq_data([], []) == ([], [])
        assert testobj.pattern_lengths == []
        assert capsys.readouterr().out == "called ExtModule._get_pattlens_from_playseqs\n"
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb')]
        nondrums = testobj.samplenames
        testobj._get_pattlens_from_playseqs = mock_get_2
        assert testobj.build_pattern_and_playseq_data(nondrums, []) == (
                [(1, 'aaa'), (2, 'bbb')], ['xxx', 'yyy'])
        assert testobj.pattern_lengths == [1, 2]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args (0, 'aaa', [])\n"
                "called ExtModule._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args (1, 'bbb', [])\n"
                "called ExtModule._remove_duplicate_patterns with args (2,)\n"
                "called ExtModule._get_pattlens_from_playseqs\n")
        testobj.samplenames = [(1, 'aaa'), (2, 'bbb'), (3, 'ccc'), (4, 'ddd')]
        assert testobj.build_pattern_and_playseq_data(nondrums, []) == (
                [(1, 'aaa'), (2, 'bbb'), (3, 'ccc'), (4, 'ddd')], ['xxx', 'yyy'])
        assert testobj.pattern_lengths == [1, 2]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args (0, 'aaa', [])\n"
                "called ExtModule._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args (1, 'bbb', [])\n"
                "called ExtModule._remove_duplicate_patterns with args (2,)\n"
                "called shared.add_letter_if_drumsample with args (2, 'ccc', [])\n"
                "called ExtModule._remove_duplicate_patterns with args (3,)\n"
                "called shared.add_letter_if_drumsample with args (3, 'ddd', [])\n"
                "called ExtModule._remove_duplicate_patterns with args (4,)\n"
                "called ExtModule._get_pattlens_from_playseqs\n")
        drums = testobj.samplenames[2:]
        assert testobj.build_pattern_and_playseq_data(nondrums, drums) == (
                [(1, 'aaa'), (2, 'bbb'), (3, 'ccc (c)'), (4, 'ddd (d)')], ['xxx', 'yyy'])
        assert testobj.pattern_lengths == [1, 2]
        assert capsys.readouterr().out == (
                "called shared.add_letter_if_drumsample with args"
                " (0, 'aaa', [(3, 'ccc'), (4, 'ddd')])\n"
                "called ExtModule._remove_duplicate_patterns with args (1,)\n"
                "called shared.add_letter_if_drumsample with args"
                " (1, 'bbb', [(3, 'ccc'), (4, 'ddd')])\n"
                "called ExtModule._remove_duplicate_patterns with args (2,)\n"
                "called shared.add_letter_if_drumsample with args"
                " (2, 'ccc', [(3, 'ccc'), (4, 'ddd')])\n"
                "called shared.add_letter_if_drumsample with args"
                " (3, 'ddd', [(3, 'ccc'), (4, 'ddd')])\n"
                # "called ExtModule._init_drumpatterns_from_single_instrument_pattern_data"
                # " with args ([(2, 'ccc'), (3, 'ddd')],)\n"
                # "called ExtModule._extend_drumpatterns_from_multi_instrument_pattern_data"
                # " with args (['singleinst', 'patterndata'],)\n"
                "called ExtModule._reorg_drumpatterns with args ([(3, 'ccc'), (4, 'ddd')],)\n"
                "called ExtModule._remove_duplicate_drum_patterns with args"
                " (['complete', 'patterndata'],)\n"
                "called ExtModule._get_pattlens_from_playseqs\n")

    def test_remove_duplicate_patterns(self, monkeypatch, capsys):
        """unittest for ExtModule.remove_duplicate_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_data = {}
        testobj.pattern_list = []
        testobj.patterns_per_inst = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        testobj._remove_duplicate_patterns(1)
        assert testobj.pattern_data == {}
        assert testobj.playseq_per_inst == {}
        assert capsys.readouterr().out == ("")

        testobj.pattern_data = {0: {0: 'patt1', 1: 'patt3'}, 1: {0: 'patt1', 1: 'patt3'},
                                2: {0: 'patt1', 1: 'patt3'}, 3: {0: 'patt2', 1: 'patt4'},
                                4: {0: 'patt1', 1: 'patt3'}}
        testobj.pattern_list = [1, 2, 3, 4, 5]
        testobj._remove_duplicate_patterns(0)
        assert testobj.patterns_per_inst[0] == ['patt1', 'patt2']
        assert testobj.playseq_per_inst == {0: [1, 1, 2, 1, -1]}
        assert capsys.readouterr().out == ""

        testobj.patterns_per_inst = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        testobj.pattern_list = [1, 2, 0, 4, 5]
        testobj._remove_duplicate_patterns(0)
        assert testobj.patterns_per_inst[0] == ['patt1', 'patt2']
        assert testobj.playseq_per_inst == {0: [1, 1, 1, 1, -1]}

        testobj.patterns_per_inst = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        testobj.pattern_list = [1, 2, 0, 3, 5]
        testobj._remove_duplicate_patterns(0)
        assert testobj.patterns_per_inst == {0: ['patt1', 'patt2']}
        assert testobj.playseq_per_inst == {0: [1, 1, 1, 2, -1]}
        assert capsys.readouterr().out == ""

    def test_remove_duplicate_drum_patterns(self, monkeypatch, capsys):
        """unittest for ExtModule.remove_duplicate_drum_patterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        # drumpatterns (arg) -> self.patterns_per_inst['drums'] / self.playseq_per_inst['drums']
        drumpatterns = {}
        testobj.pattern_list = []
        testobj.patterns_per_inst = {}
        testobj.playseq_per_inst = testee.collections.defaultdict(list)
        testobj._remove_duplicate_drum_patterns(drumpatterns)
        assert testobj.patterns_per_inst['drums'] == []
        assert testobj.playseq_per_inst == {}

        drumpatterns = {
                1: {'len': [('x', 4), ('y', 4)], 'x': [0, 2], 'y': [1, 3]},
                2: {'len': [('x', 4), ('y', 4)], 'x': [0, 2], 'y': [1, 3]},
                3: {'len': [('x', 4), ('y', 4)], 'x': [0, 1, 2, 3], 'y': [1, 3]},
                4: {'len': [('x', 4), ('y', 4)], 'x': [0, 2], 'y': [1, 2, 3]},
                }
        testobj.pattern_list = [1, 2, 1, 2, 3, 4]
        # testobj.pattern_data = {'drums': ''}
        # testobj.playseq = [1, 2, 3]
        # testobj.songlen = 2
        # testobj.playseq_per_inst = {'drums': []}
        # samplist = [(1, 's'), (2, 'b'), (3, 'bs')]
        # testobj.patterns = {1: {0: [4, (0, 'E 5'), (2, 'E 5')], 1: [4, (0, 'E 5'), (2, 'E 5')],
        #                         2: [4, (0, 'E 5'), (2, 'E 5')], 3: [4, (1, 'E 5'), (3, 'E 5')],
        #                         4: [4, (0, 'E 5'), (2, 'E 5')]},
        #                     2: {0: [4, (1, 'E 5'), (2, 'E 5')], 1: [4, (1, 'E 5'), (2, 'E 5')],
        #                         2: [4, (1, 'E 5'), (2, 'E 5')], 3: [4, (0, 'E 5'), (4, 'E 5')],
        #                         4: [4, (1, 'E 5'), (2, 'E 5')]},
        #                     4: {0: [4, (0, 0)]}}
        testobj._remove_duplicate_drum_patterns(drumpatterns)
        assert testobj.patterns_per_inst['drums'] == [{'len': 4, 'x': [0, 2], 'y': [1, 3]},
                                                      {'len': 4, 'x': [0, 1, 2, 3], 'y': [1, 3]},
                                                      {'len': 4, 'x': [0, 2], 'y': [1, 2, 3]}]
        assert testobj.playseq_per_inst['drums'] == [1, 1, 1, 1, 2, 3]
        # 317 melding ongelijke lengtes
        # 351 seq niet in renumber

    # def test_init_drumpatterns_from_single_   instrument_pattern_data(self, monkeypatch, capsys):
    def test_reorg_drumpatterns(self, monkeypatch, capsys):
        # """unittest for ExtModule._init_drumpatterns_from_single_instrument_pattern_data
        """unittest for ExtModule._reorg_drumpatterns
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.samplenames = [(0, 'aaa'), (1, 'bbb'), (2, 'ccc'), (3, 'ddd')]
        testobj.pattern_data = {0: {0: {0: ['x'], 1: ['y'], 2: ['z'], 'len': 2},
                                    1: {0: ['q'], 1: ['r'], 2: ['s'], 'len': 2},
                                    2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}},
                                1: {0: {0: ['x'], 1: ['y'], 2: ['z'], 'len': 2},
                                    1: {0: ['q'], 1: ['r'], 2: ['s'], 'len': 2},
                                    2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}},
                                2: {0: {0: ['x'], 1: ['y'], 2: ['z'], 'len': 2},
                                    1: {0: ['l'], 1: ['m'], 2: ['n'], 'len': 2},
                                    2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}},
                                3: {0: {0: ['a'], 1: ['b'], 2: ['c'], 'len': 2},
                                    1: {0: ['q'], 1: ['r'], 2: ['s'], 'len': 2},
                                    2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}}}
        samplist = [(1, 'a'), (2, 'b'), (3, 'ab')]
        # result = testobj._init_drumpatterns_from_single_instrument_pattern_data(samplist)
        result = testobj._reorg_drumpatterns(samplist)
        assert result == {0: {'a': ['g', 'x'], 'b': ['g', 'q'],
                              'len': [('a', 2), ('b', 2), ('a', 2), ('b', 2)]},
                          1: {'a': ['g', 'x'], 'b': ['g', 'q'],
                              'len': [('a', 2), ('b', 2), ('a', 2), ('b', 2)]},
                          2: {'a': ['g', 'x'], 'b': ['g', 'l'],
                              'len': [('a', 2), ('b', 2), ('a', 2), ('b', 2)]},
                          3: {'a': ['a', 'g'], 'b': ['g', 'q'],
                              'len': [('a', 2), ('b', 2), ('a', 2), ('b', 2)]}}
        assert capsys.readouterr().out == ""

    # def _test_extend_drumpatterns_from_multi_instrument_pattern_data(self, monkeypatch, capsys):
    #     """unittest for ExtModule._extend_drumpatterns_from_multi_instrument_pattern_data
    #     """
    #     testobj = self.setup_testobj(monkeypatch, capsys)
    #     testobj.samplenames = [(0, 'aaa'), (1, 'bbb'), (2, 'ccc'), (3, 'ddd')]
    #     testobj.pattern_data = {0: {0: {0: ['x'], 1: ['y'], 2: ['z'], 'len': 2},
    #                                 1: {0: ['q'], 1: ['r'], 2: ['s'], 'len': 2},
    #                                 2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}},
    #                             1: {0: {0: ['x'], 1: ['y'], 2: ['z'], 'len': 2},
    #                                 1: {0: ['q'], 1: ['r'], 2: ['s'], 'len': 2},
    #                                 2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}},
    #                             2: {0: {0: ['x'], 1: ['y'], 2: ['z'], 'len': 2},
    #                                 1: {0: ['l'], 1: ['m'], 2: ['n'], 'len': 2},
    #                                 2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}},
    #                             3: {0: {0: ['a'], 1: ['b'], 2: ['c'], 'len': 2},
    #                                 1: {0: ['q'], 1: ['r'], 2: ['s'], 'len': 2},
    #                                 2: {0: ['g'], 1: ['h'], 2: ['i'], 'len': 2}}}
    #     samplist = [(1, 'a'), (2, 'b'), (3, 'ab')]
    #     result = testobj._extend_drumpatterns_from_multi_instrument_pattern_data({})
    #     assert result == {}
    #     assert capsys.readouterr().out == ("")

    def test_get_pattlens_from_playseqs(self, monkeypatch, capsys):
        """unittest for ExtModule._get_pattlens_from_playseqs
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.playseq_per_inst = {1: [1, 2], 2: [1, 2, 3], 3: [1, 2]}
        testobj.patterns_per_inst = {1: {0: {'len': 2}, 1: {'len': 2}, 2: {'len': 2}},
                                     2: {0: {'len': 2}, 1: {'len': 2}, 2: {'len': 2}},
                                     3: {0: {'len': 2}, 1: {'len': 2}, 2: {'len': 2}}}
        assert testobj._get_pattlens_from_playseqs() == (
                [2, 2, 2], ['Alarm! Niet alle tracks hebben evenveel pattern events'])
        assert capsys.readouterr().out == ""
        testobj.playseq_per_inst = {1: [1, 2, 3], 2: [1, 2, 3], 3: [1, 2, 3]}
        testobj.patterns_per_inst = {1: {0: {'len': 4}, 1: {'len': 4}, 2: {'len': 4}},
                                     2: {0: {'len': 4}, 1: {'len': 3}, 2: {'len': 4}},
                                     3: {0: {'len': 4}, 1: {'len': 4}, 2: {'len': 4}}}
        assert testobj._get_pattlens_from_playseqs() == (
                [4, 4, 4], ['Alarm! Verschillende lengtes voor pattern event 1'])
        assert capsys.readouterr().out == ""
        testobj.playseq_per_inst = {1: [1, 2, 3], 2: [1, -1, 3], 3: [1, 2, 3]}
        assert testobj._get_pattlens_from_playseqs() == ([4, 4, 4], [])
        assert capsys.readouterr().out == ""

    def test_prepare_print_drums(self, monkeypatch, capsys):
        """unittest for ExtModule.prepare_print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.playseq_per_inst = {'drums': []}
        testobj.pattern_lengths = []
        testobj.patterns_per_inst = {'drums': {}}
        testobj.prepare_print_drums('')
        assert testobj.all_drum_events == {}
        assert capsys.readouterr().out == ""
        testobj.playseq_per_inst = {'drums': [1, 2, -1, 3]}
        testobj.pattern_lengths = [4, 4, 4, 4]
        testobj.patterns_per_inst = {'drums':  [{'s': [0, 2], 'b': [1, 2], 'len': 4},
                                                {'s': [], 'b': [1, 2], 'len': 4},
                                                {'s': [1, 3], 'b': [0, 4], 'len': 4}]}
        testobj.prepare_print_drums('')
        assert testobj.all_drum_events == {}
        assert capsys.readouterr().out == ""
        testobj.prepare_print_drums('sb')
        assert testobj.all_drum_events == {
            's': ['s', '.', 's', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', 's', '.', 's'],
            'b': ['.', 'b', 'b', '.', '.', 'b', 'b', '.', '.', '.', '.', '.', 'b', '.', '.', '.']}
        assert capsys.readouterr().out == ""

    def test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for ExtModule.prepare_print_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.playseq_per_inst = {}
        # testobj.lengths = [4, 4, 4]
        testobj.pattern_lengths = [0, 4, 4, 4]
        testobj.patterns_per_inst = {}
        instlist = ['aaa', 'bbb']
        testobj.prepare_print_instruments([])
        assert testobj.all_note_tracks == {}
        assert testobj.all_notes == {}
        assert capsys.readouterr().out == ("")
        testobj.patterns_per_inst = {1: {}, 2: {}}
        testobj.playseq_per_inst = {1: [], 2: []}
        testobj.prepare_print_instruments([(1, 0), (2, 1)])
        assert testobj.all_note_tracks == {}
        # assert testobj.all_notes == {0: set(), 1: set()}
        assert testobj.all_notes == {1: set(), 2: set()}
        assert capsys.readouterr().out == ""
        testobj.playseq_per_inst = {1: [1, 2, -1, 3], 2: [-1, 1, 2, 3]}
        testobj.patterns_per_inst = {
                1: [{65: [0], 61: [2], 'len': 4}, {65: [1], 61: [2], 'len': 4},
                    {65: [0], 61: [2], 'len': 4}],
                2: [{'len': 4}, {63: [1, 2], 'len': 4}, {63: [1, 2], 'len': 4}],
                3: [{65: [1], 61: [3], 'len': 4}, {61: [0], 65: [4], 'len': 4},
                    {61: [0], 65: [3, 4], 'len': 4}]}
        testobj.prepare_print_instruments([(1, 0), (2, 1)])
        assert testobj.all_note_tracks == {
                1: {65: ['...', 'E 5', '...', '...', '...', '...', '...', '...',
                         'E 5', '...', '...', '...'],
                    61: ['...', '...', 'C 5', '...', '...', '...', '...', '...',
                         '...', '...', 'C 5', '...', ]},
                2: {63: ['...', 'D 5', 'D 5', '...', '...', 'D 5', 'D 5', '...']}}
        # dat het tweede sample korter is komt doordat het eerste pattern geen noten bevat;
        # in de praktijk komt dit niet voor omdat in de bijbehorende playseq dan een -1 voorkomt
        assert testobj.all_notes == {1: {61, 65}, 2: {63}}
        assert capsys.readouterr().out == ""

    def test_print_general_data(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.print_general_data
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
        testobj.print_general_data([(1, 'aaa'), (2, 'bbb')], [])
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'xxx')\n"
                "called shared.build_inst_list with args ([(1, 'aaa'), (2, 'bbb')],)\n"
                "called shared.build_patt_list with args (1, 'aaa', 'pattern')\n"
                "called shared.build_patt_list with args (2, 'bbb', [])\n")
        # helaas pakt dit de output van print naar sysout niet ook op
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_general_data([], ['warning', 'message'], full=True, out=out)
        assert outfile.read_text() == ("header\ninst\nlist\nwarning\nmessage\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'xxx')\n"
                # "called shared.build_inst_list with args ([(1, 'aaa'), (2, 'bbb')],)\n")
                "called shared.build_inst_list with args ([],)\n")
        # testobj.samplenames = [(1, 'aaa'), (2, 'bbb'), (3, 'ccc'), (4, 'ddd')]
        testobj.playseq_per_inst = {0: 'pattern', 1: [], 'drums': 'pattern'}
        with outfile.open('w') as out:
            testobj.print_general_data([(0, 'aaa'), (1, 'bbb'), (2, 'zzz')], [], out=out)
        assert outfile.read_text() == ("header\ninst\nlist\n"
                                       "Patterns per instrument:\n\n"
                                       "patt\nlist\n"
                                       "patt\nlist\n"
                                       "patt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'xxx')\n"
                "called shared.build_inst_list with args ([(0, 'aaa'), (1, 'bbb'), (2, 'zzz')],)\n"
                "called shared.build_patt_list with args (0, 'aaa', 'pattern')\n"
                "called shared.build_patt_list with args (1, 'bbb', [])\n"
                "called shared.build_patt_list with args ('', 'Drums', 'pattern')\n")

    def test_print_drums(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.print_drums
        """
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        # testobj.pattern_data = {'drums':  [
        #         {'s': [(0, 'E 5'), (2, 'E 5')], 'b': [(1, 'E 5'), (2, 'E 5')],'len': 4},
        #         {'s': [], 'b': [(1, ''), (2, '')],'len': 4},
        #         {'s': [(1, 'E 5'), (3, 'E 5')], 'b': [(0, 'E 5'), (4, 'E 5')],'len': 4}]}
        testobj.patterns_per_inst = {'drums':  [{'s': [0, 2], 'b': [1, 2], 'len': 4},
                                                {'s': [], 'b': [1, 2], 'len': 4},
                                                {'s': [1, 3], 'b': [0, 4], 'len': 4}]}
        testobj.print_drums('sb')
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ""
        testobj.patterns_per_inst = {'drums':  [{'s': [0, 2], 'b': [1, 2], 'len': 4},
                                                {'s': [], 'b': [1, 2], 'len': 4},
                                                {'s': [1, 3], 'b': [0, 4], 'len': 4}]}
        with outfile.open('w') as out:
            testobj.print_drums('sb', out=out)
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
        """unittest for ExtModule.print_instrument
        """
        outfile = tmp_path / 'outfile'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.patterns_per_inst = {1: []}
        testobj.print_instrument(1)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ""
        testobj.patterns_per_inst = {1: [{'len': 4}]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, out=out)
        assert capsys.readouterr().out == ""
        # testobj.pattern_data = {1: [[4, (1, 'x')]]}
        # with outfile.open('w') as out:
        #     testobj.print_instrument(1, _out=out)
        # assert capsys.readouterr().out == ""
        # testobj.pattern_data = {
        #         1: [[4, (0, 'E 5'), (2, 'C 5')], [4, (1, 'E 5'), (2, 'C 5')]],
        #         2: [[4], [4, (1, ''), (2, '')]],
        #         3: [[4, (1, 'E 5'), (3, 'C 5')], [4, (0, 'C 5'), (4, 'E 5')]]}
        testobj.patterns_per_inst = {
                1: [{65: [0], 61: [2], 'len': 4}, {65: [1], 61: [2], 'len': 4},
                    {65: [0], 61: [2], 'len': 4}],
                2: [{'len': 4}, {63: [1, 2], 'len': 4}, {63: [1, 2], 'len': 4}],
                3: [{65: [1], 61: [3], 'len': 4}, {61: [0], 65: [4], 'len': 4},
                    {61: [0], 65: [3, 4], 'len': 4}]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, out=out)
        assert outfile.read_text() == ("pattern  1:\n"
                                       "            E 5 ... ... ...\n"
                                       "            ... ... C 5 ...\n\n"
                                       "pattern  2:\n"
                                       "            ... E 5 ... ...\n"
                                       "            ... ... C 5 ...\n\n"
                                       "pattern  3:\n"
                                       "            E 5 ... ... ...\n"
                                       "            ... ... C 5 ...\n\n")
        assert capsys.readouterr().out == ""

    def test_print_drums_full(self, monkeypatch, capsys, tmp_path):
        """unittest for ExtModule.print_drums_full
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
        testobj.pattern_lengths = []
        testobj.all_drum_events = []
        testobj.print_drums_full(printseq, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ''
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, out=out)
        assert outfile.read_text() == ''
        assert capsys.readouterr().out == ("")
        testobj.pattern_lengths = [3, 3, 3]
        testobj.all_drum_events = {'x': [], 'y': []}
        opts = {'max_events': 4, 'short_format': True, 'crop_empty': False}
        with outfile.open('w') as out:
            testobj.print_drums_full('', opts, out=out)
        assert outfile.read_text() == ".\n\n.\n\n"
        assert capsys.readouterr().out == ""
        testobj.all_drum_events = {'x': ['x', ' ', 'x', 'x', ' ', 'x', ' ', 'x', ' '],
                                   'y': [' ', 'y', ' ', 'y', ' ', 'y', ' ', 'y', 'y']}
        with outfile.open('w') as out:
            testobj.print_drums_full(printseq, opts, out=out)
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
            testobj.print_drums_full(printseq, opts, out=out)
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
            testobj.print_drums_full(printseq, opts, out=out)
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
        """unittest for ExtModule.print_instrument_full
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
        testobj.pattern_lengths = []
        testobj.all_note_tracks = {}
        testobj.all_notes = {}
        opts = {'max_events': 4, 'crop_empty': False}  # short_format is hier niet interessant
        sample = 'xxx'
        testobj.print_instrument_full(sample, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ("")
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, out=out)
        assert outfile.read_text() == ("")
        assert capsys.readouterr().out == ("")
        testobj.pattern_lengths = [4, 4, 4, 4]
        testobj.all_note_tracks = {'xxx': {}, 'yyy': {} }
        testobj.all_notes = {'xxx': [], 'yyy': []}
        with outfile.open('w') as out:
            testobj.print_instrument_full(sample, opts, out=out)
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
            testobj.print_instrument_full(sample, opts, out=out)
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
            testobj.print_instrument_full(sample, opts, out=out)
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
            testobj.print_instrument_full(sample, opts, out=out)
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
        """unittest for ExtModule.print_all_instruments_full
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
        testobj.samplenames = [(1, 'xxx'), (2, 'yyy'), (3, 'ccc'), (4, 'ddd')]
        testobj.pattern_lengths = []
        testobj.all_drum_events = {}
        testobj.all_note_tracks = {}
        testobj.all_notes = {}
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        instlist = [(1, 'xxx'), (2, 'yyy')]
        printseq = 'xy'
        testobj.print_all_instruments_full(instlist, printseq, opts)
        # de op deze manier geredirecte uitvoer wordt helaas niet meegecaptured
        assert capsys.readouterr().out == ("")
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, out=out)
        assert outfile.read_text() == "\n"
        assert capsys.readouterr().out == ""
        testobj.pattern_lengths = [3, 3, 3]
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
        testobj.all_drum_events = {'x': ['x', ' ', 'x', 'x', ' ', 'x', ' ', 'x', ' '],
                                   'y': [' ', 'y', ' ', 'y', ' ', 'y', ' ', 'y', 'y']}
        testobj.all_note_tracks = {
                1: {'D#4': ['...', '...', '...', 'D#4', '...', 'D#4', '...', 'D#4', '...'],
                    'B 3': ['B 3', '...', 'B 3', '...', '...', '...', 'B 3', 'B 3', 'B 3']},
                2: {'D#4': ['...', 'D#4', '...', '...', '...', '...', 'D#4', '...', 'D#4'],
                    'B 3': ['B 3', 'B 3', '...', 'B 3', 'B 3', '...', '...', '...', '...' ]}}
        testobj.all_notes = {1: ['D#4', 'B 3'], 2: ['D#4', 'B 3']}
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, out=out)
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
                "called shared.print_or_crop with args ('...', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '...', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        opts['short_format'] = False
        opts['crop_empty'] = True
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, out=out)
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
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")

        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print_2)
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, printseq, opts, out=out)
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
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('B 3', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('D#4', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('...', '...', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args (' ', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args ('y', '.', True,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")


def test_get_note_name(monkeypatch, capsys):
    """unittest for xmreader.get_note_name
    """
    def mock_get(inp):
        print(f"called shared.get_note_name with arg '{inp}'")
        return 'note name'
    monkeypatch.setattr(testee.shared, 'get_note_name', mock_get)
    assert testee.get_note_name(0) == "..."
    assert capsys.readouterr().out == ""
    assert testee.get_note_name(1) == "note name"
    assert capsys.readouterr().out == "called shared.get_note_name with arg '1'\n"


def test_read_string(monkeypatch, capsys):
    """unittest for xmreader.read_string
    """
    assert testee.read_string(io.BytesIO(b'Arargh'), 1) == "A"
    assert testee.read_string(io.BytesIO(b'Arargh'), 2) == "Ar"
    assert testee.read_string(io.BytesIO(b'Arargh'), 3) == "Ara"
    assert testee.read_string(io.BytesIO(b'Arargh'), 4) == "Arar"
    assert testee.read_string(io.BytesIO(b'Arargh'), 5) == "Ararg"
    assert testee.read_string(io.BytesIO(b'Arargh'), 6) == "Arargh"

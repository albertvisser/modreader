"""unittests for ./readerapp/rppreader.py
"""
from readerapp import rppreader as testee


class TestRppFile:
    """unittests for rppreader.RppFile
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for rppreader.RppFile object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called RppFile.__init__ with args', args)
        monkeypatch.setattr(testee.RppFile, '__init__', mock_init)
        testobj = testee.RppFile()
        assert capsys.readouterr().out == 'called RppFile.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys):
        """unittest for RppFile.__init__
        """
        def mock_read(self):
            print('called RppFile.read')
            self.instruments = {1: 'xxx', 2: 'yyy'}
            self.patterns = {1: [(1, {'drumtrack': False})], 2: [(1, {'drumtrack': True})]}
        monkeypatch.setattr(testee.RppFile, 'read', mock_read)
        testobj = testee.RppFile('filename')
        assert testobj.filename == 'filename'
        assert testobj.weirdness == []
        assert testobj.instruments == {1: 'xxx', 2: 'yyy'}
        assert testobj,patterns == {1: [(1, {'drumtrack': False})], 2: [(1, {'drumtrack': True})]}
        assert testobj.pattern_list == {}
        assert testobj.nondrums == ['xxx']
        assert testobj.drums == ['yyy (*)']
        assert capsys.readouterr().out == "called RppFile.read\n"

    # moet nog verder opgedeeld worden - 115 regels is te veel
    def _test_read(self, monkeypatch, capsys):
        """unittest for RppFile.read
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.read() == "expected_result"
        assert capsys.readouterr().out == ("")

    def test_start_track(self, monkeypatch, capsys):
        """unittest for RppFile._start_track
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._start_track('{604D0845-C894-4422-B3F7-3CD51F610A63}')
        assert testobj.current_track == '604D0845-C894-4422-B3F7-3CD51F610A63'
        assert testobj.in_track
        assert capsys.readouterr().out == ""

    def test_process_name(self, monkeypatch, capsys):
        """unittest for RppFile._process_name
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instrument_number = 0
        testobj.instruments = {}
        testobj.in_pattern = False
        testobj._process_name('"xxx"')
        assert testobj.instrument_number == 1
        assert testobj.instruments[1] == 'xxx'
        assert capsys.readouterr().out == ""
        testobj.in_pattern = True
        testobj._process_name('"xxx"')
        assert testobj.pattern_props == {'name': 'xxx'}
        assert capsys.readouterr().out == ""

    def test_start_item(self, monkeypatch, capsys):
        """unittest for RppFile._start_item
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._start_item('')
        assert testobj.in_pattern
        assert testobj.pattern_no == 0
        assert capsys.readouterr().out == ""

    def test_start_source(self, monkeypatch, capsys):
        """unittest for RppFile._start_source
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._start_source('xxx')
        assert testobj.ignore
        assert testobj.in_source
        assert capsys.readouterr().out == ""
        testobj._start_source('MIDI')
        assert not testobj.ignore
        assert testobj.in_source
        assert capsys.readouterr().out == ""

    def test_start_data(self, monkeypatch, capsys):
        """unittest for RppFile._start_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.pattern_props = {}
        testobj.ignore = True
        testobj._start_data('1 384 ON')
        assert capsys.readouterr().out == ""
        testobj.ignore = False
        testobj._start_data('1 384 ON')
        assert testobj.pattern_props['resolution'] == 384
        assert testobj.pattern_data == {}
        testobj.pattern_data[1].append('2')   # should not fail
        assert testobj.pattern_data == {1: ['2']}
        assert testobj.timing == 0
        assert testobj.track_start
        assert testobj.pattern_events == {}
        testobj.pattern_events[1].append('2')  # should not fail
        assert testobj.pattern_events == {1: ['2']}
        assert capsys.readouterr().out == ""

    def test_process_event(self, monkeypatch, capsys):
        """unittest for RppFile._process_event
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.patterns = testee.collections.defaultdict(list)
        testobj.pattern_list = testee.collections.defaultdict(list)
        testobj.pattern_events = testee.collections.defaultdict(list)
        testobj.pattern_no = 0
        testobj.pattern_length = 0
        testobj.pattern_props = {}
        testobj.timing = 0
        testobj.track_start = True
        testobj.ignore = True
        testobj._process_event('0 c0 14 00')
        assert testobj.patterns == {}
        assert testobj.pattern_list == {}
        assert testobj.pattern_events == {}
        assert testobj.pattern_no == 0
        assert testobj.pattern_length == 0
        assert testobj.pattern_props == {}
        assert testobj.timing == 0
        assert testobj.track_start
        assert capsys.readouterr().out == ("")
        testobj.ignore = False
        testobj.pattern_props = {'resolution': 384}
        testobj.instrument_number = 1
        # breakpoint()
        testobj._process_event('0 c0 14 00')
        assert testobj.patterns == {}
        assert testobj.pattern_list == {1: [[1, 0]]}
        assert testobj.pattern_events == {}
        assert testobj.pattern_no == 1
        assert testobj.pattern_length == 0
        assert testobj.pattern_props == {'resolution': 384}
        assert testobj.timing == 0
        assert not testobj.track_start
        assert capsys.readouterr().out == ("")
        testobj._process_event('0 90 42 6d')
        assert testobj.patterns == {}
        assert testobj.pattern_list == {1: [[1, 0]]}
        assert testobj.pattern_events == {66: [0]}
        assert testobj.pattern_no == 1
        assert testobj.pattern_length == 0
        assert testobj.pattern_props == {'resolution': 384, 'drumtrack': False}
        assert testobj.timing == 0
        assert not testobj.track_start
        assert capsys.readouterr().out == ("")
        # 214-218   new pattern after existing pattern
        # 224->226  new event in same pattern
        # 229       velocity 00
        # 232->236  self.pattern_props already contains 'drumtrack'
        # 235       - and changes to True

    def test_finalize(self, monkeypatch, capsys):
        """unittest for RppFile._finalize
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.patterns = testee.collections.defaultdict(list)
        testobj.pattern_list = testee.collections.defaultdict(list)
        testobj.pattern_no = 1
        testobj.pattern_props = {'x': 'y'}
        testobj.pattern_events = {1: ['2']}
        testobj.pattern_length = 4
        testobj.in_source = True
        testobj.instrument_number = 1
        testobj.patterns = {1: []}
        testobj.pattern_list = {1: ['', []]}
        testobj.in_pattern = True
        testobj.in_track = True
        testobj._finalize('')
        assert testobj.patterns == {1: [(1, {'x': 'y'}, {1: ['2']})]}
        assert testobj.pattern_list == {1: ['', [4]]}
        assert not testobj.in_source
        assert testobj.in_pattern
        assert testobj.in_track
        assert capsys.readouterr().out == ""
        testobj._finalize('')
        assert not testobj.in_source
        assert not testobj.in_pattern
        assert testobj.in_track
        assert capsys.readouterr().out == ""
        testobj._finalize('')
        assert not testobj.in_source
        assert not testobj.in_pattern
        assert not testobj.in_track
        assert capsys.readouterr().out == ""
        testobj._finalize('')
        assert not testobj.in_source
        assert not testobj.in_pattern
        assert not testobj.in_track
        assert capsys.readouterr().out == ""

    def test_process(self, monkeypatch, capsys, tmp_path):
        """unittest for RppFile.process
        """
        class MockApp:
            "stub"
            def __init__(self):
                "drum samples en de manier waarop ze moeten wordden weergegeven"
                self.list_samples = 'list_samples'
                self.mark_samples = 'mark_samples'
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
        def mock_print_gen(*args, **kwargs):
            print('called RppFile.print_general_data with args', args, kwargs)
        def mock_print_inst(*args):
            print('called RppFile.print_instrument with args', args)
            return []
        def mock_print_inst_2(*args):
            print('called RppFile.print_instrument with args', args)
            return ['xxx']
        def mock_print_inst_full(*args):
            print('called RppFile.print_instrument_full with args', args)
        def mock_print_all_full(*args, **kwargs):
            print('called RppFile.print_all_instruments_full with args', args, kwargs)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {1: 'aaa', 2: 'bbb', 3: 'Drums'}
        testobj.prepare_print_instruments = mock_print_prep_inst
        testobj.print_general_data = mock_print_gen
        testobj.print_instrument = mock_print_inst
        testobj.print_instrument_full = mock_print_inst_full
        testobj.print_all_instruments_full = mock_print_all_full
        mainapp = MockApp()
        options = {'continuous': False, 'single_file': True}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ()\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args (False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_all_instruments_full with args"
                " (['aaa', 'bbb', 'Drums'], {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        options = {'continuous': True, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ()\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args (True,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument_full with args"
                " (1, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument_full with args"
                " (2, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'Drums'\n"
                "called RppFile.print_instrument_full with args"
                " (3, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/Drumsfile'"
                " mode='w' encoding='UTF-8'>)\n")
        options = {'continuous': False, 'single_file': False}
        testobj.print_instrument = mock_print_inst_2
        assert testobj.process(mainapp, options) == ['track 1: xxx',
                                                     'track 2: xxx',
                                                     'track 3: xxx']
        assert capsys.readouterr().out == (
                "called RppFile.prepare_print_instruments with args ()\n"
                "called ReaderApp.get_general_filename\n"
                "called RppFile.print_general_data with args (False,"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='w' encoding='UTF-8'>) {{}}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called RppFile.print_instrument with args"
                f" (1, <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called RppFile.print_instrument with args"
                f" (2, <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'Drums'\n"
                "called RppFile.print_instrument with args"
                f" (3, <_io.TextIOWrapper name='{tmp_path}/Drumsfile'"
                " mode='w' encoding='UTF-8'>)\n")
        # 275 dubbele naam gevonden
        # 281 name in dubbel

    def test_prepare_print_instruments(self, monkeypatch, capsys, tmp_path):
        """unittest for RppFile.prepare_print_instruments
        """
        def mock_compute(self):
            print('called RppFile._compute_total_length')
            self.total_length = 8
        def mock_analyze(*args):
            print('called shared.analyze_pitch with args', args)
            return f'N{args[0]}', args[0], ''
        def mock_analyze_2(*args):
            print('called shared.analyze_pitch with args', args)
            return '', args[0], f'message {args[0]}'
        def mock_get(arg):
            print(f'called shared.get_inst_name with arg {arg}')
            # return ' xyz'[arg]
            return f'N{arg}'
        monkeypatch.setattr(testee.shared, 'note2drums', 0)
        monkeypatch.setattr(testee.shared, 'get_inst_name', mock_get)
        monkeypatch.setattr(testee.shared, 'analyze_pitch', mock_analyze)
        monkeypatch.setattr(testee.RppFile, '_compute_total_length', mock_compute)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {}
        testobj.old_pattern_list = {}
        testobj.old_patterns = {}
        testobj.prepare_print_instruments()
        assert testobj.all_note_tracks == {}
        assert testobj.all_notes == {}
        assert testobj.unlettered == set()
        assert capsys.readouterr().out == "called RppFile._compute_total_length\n"

        testobj.instruments = {1: 'xxx', 2: 'yyy'}
        testobj.old_pattern_list = {1: [[1, 0, 1], [2, 4, 2]], 2: [[1, 0, 3]]}
        testobj.old_patterns = {1: [(1, {'drumtrack': False}, {1: [1, 3]}), (2, {}, {})],
                                2: [(1, {'drumtrack': True}, {2: [2, 4]})]}
        testobj.prepare_print_instruments()
        assert testobj.all_note_tracks == {
                1: {1: ['...', 'N1', '...', 'N1', '...', '...', '...', '...']},
                2: {'N2': ['.', '.', 'N2', '.', 'N2', '.', '.', '.']}}
        assert testobj.all_notes == {1: {1}, 2: {2}}
        assert testobj.unlettered == set()
        assert testobj.total_length == 8
        assert capsys.readouterr().out == ("called RppFile._compute_total_length\n"
                                           "called shared.analyze_pitch with args (1, False)\n"
                                           "called shared.analyze_pitch with args (1, False)\n"
                                           "called shared.get_inst_name with arg 2\n"
                                           "called shared.analyze_pitch with args (2, True)\n")
        monkeypatch.setattr(testee.shared, 'analyze_pitch', mock_analyze_2)
        testobj.instruments = {1: 'xxx', 2: 'yyy'}
        testobj.old_pattern_list = {1: [[1, 0, 1], [2, 4, 2]], 2: [[1, 0, 3]]}
        testobj.old_patterns = {1: [(1, {'drumtrack': False}, {1: [1, 3]}), (2, {}, {1: [1, 3]})],
                                2: [(1, {'drumtrack': True}, {2: [2, 4]})]}
        # breakpoint()
        testobj.prepare_print_instruments()
        assert testobj.all_note_tracks == {
                1: {1: ['...', '...', '...', '...', '...', '...', '...', '...']},
                2: {'N2': ['.', '.', '.', '.', '.', '.', '.', '.']}}
        assert testobj.all_notes == {1: {1}, 2: {2}}
        assert testobj.unlettered == {'message 2', 'message 1'}
        assert testobj.total_length == 8
        assert capsys.readouterr().out == ("called RppFile._compute_total_length\n"
                                           "called shared.analyze_pitch with args (1, False)\n"
                                           "called shared.analyze_pitch with args (1, False)\n"
                                           "called shared.get_inst_name with arg 2\n"
                                           "called shared.analyze_pitch with args (2, True)\n")
        # 322

    def test_compute_total_length(self, monkeypatch, capsys, tmp_path):
        """unittest for RppFile._compute_total_length
        """
        monkeypatch.setattr(testee.shared, 'tick_factor', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {}
        testobj.old_pattern_list = {}
        testobj.old_patterns = {}
        testobj._compute_total_length()
        assert testobj.total_length == 0
        testobj.instruments = {1: 'xxx', 2: 'yyy'}
        testobj.old_pattern_list = {1: [[1, 1, 2]], 2: [[2, 3, 3]]}
        testobj.old_patterns = {1: [(1, {}, {1: [1, 3]})], 2: [(1, {}, {2: [2, 4]})]}
        testobj._compute_total_length()
        assert testobj.total_length == 8

    def test_print_general_data(self, monkeypatch, capsys, tmp_path):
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
        testobj.instruments = {}
        testobj.pattern_list = {}
        testobj.print_general_data(full=True)
        # redirected print output is unfortunately not captured
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([],)\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_general_data(stream=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([],)\n"
                "called shared.build_patt_list with args ()\n")
        testobj.instruments = {1: 'xxx', 2: 'yyy'}
        testobj.pattern_list = {1: [(0, 0), (1, 1), (3, 1)], 2: [(0, 0), (1, 0)]}
        with outfile.open('w') as out:
            testobj.print_general_data(stream=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\npatt\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('project', 'testfile')\n"
                "called shared.build_inst_list with args ([(1, 'xxx'), (2, 'yyy')],)\n"
                "called shared.build_patt_list with args ()\n"  # waarom 1x leeg er tussen?
                "called shared.build_patt_list with args (1, 'xxx', [0, 1, 1])\n"
                "called shared.build_patt_list with args (2, 'yyy', [0, 0])\n")
        # 342->345
        # 348

    def test_print_instrument(self, monkeypatch, capsys, tmp_path):
        """unittest for RppFile.print_instrument
        """
        def mock_analyze(*args):
            print('called shared.analyze_pitch with args', args)
            return f'N{args[0]}', args[0], ''
        def mock_analyze_2(*args):
            print('called shared.analyze_pitch with args', args)
            return '', args[0], f'message {args[0]}'
        monkeypatch.setattr(testee.shared, 'analyze_pitch', mock_analyze)
        monkeypatch.setattr(testee.shared, 'line_start', '>>> ')
        # monkeypatch.setattr(testee.shared, 'per_line', 4)
        monkeypatch.setattr(testee.shared, 'tick_factor', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)
        # testobj.instruments = {1: ('xxx', 1), 2: ('drums', 10)}
        testobj.patterns = {1: []}
        testobj.print_instrument(1) == []
        # redirected print output is not captured
        assert capsys.readouterr().out == ""
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_instrument(1, stream=out)
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ""
        # testobj.patterns = {1: [(1, {'drumtrack': False}, {64: []})]}
        # with outfile.open('w') as out:
        #     testobj.print_instrument(1, stream=out)
        # assert outfile.read_text() == "pattern  1:\n\n"
        # assert capsys.readouterr().out == ""
        testobj.patterns = {1: [(1, {'drumtrack': False}, {64: [0, 2, 3], 68: [1]})]}
        with outfile.open('w') as out:
            assert testobj.print_instrument(1, stream=out) == set()
        assert outfile.read_text() == "pattern  1:\n>>> ... N68 ... ...\n>>> N64 ... N64 N64\n\n"
        assert capsys.readouterr().out == ("called shared.analyze_pitch with args (64, False)\n"
                                           "called shared.analyze_pitch with args (68, False)\n")
        testobj.patterns = {2: [(1, {'drumtrack': True}, {35: [0, 2, 3], 42: [1]})]}
        with outfile.open('w') as out:
            assert testobj.print_instrument(2, stream=out) == set()
        assert outfile.read_text() == "pattern  1:\n>>> N35.N35N35\n>>> .N42..\n\n"
        assert capsys.readouterr().out == ("called shared.analyze_pitch with args (35, True)\n"
                                           "called shared.analyze_pitch with args (42, True)\n")
        monkeypatch.setattr(testee.shared, 'analyze_pitch', mock_analyze_2)
        with outfile.open('w') as out:
            assert testobj.print_instrument(2, stream=out) == {"message 35", "message 42"}
        assert outfile.read_text() == "pattern  1:\n>>> .\n>>> ...\n\n"
        assert capsys.readouterr().out == ("called shared.analyze_pitch with args (35, True)\n"
                                           "called shared.analyze_pitch with args (42, True)\n")
        # 394->397 empty pattern

    def test_print_instrument_full(self, monkeypatch, capsys, tmp_path):
        """unittest for RppFile.print_instrument_full
        """
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.total_length = 7
        # testobj.instruments = {1: ['xxx', 1], 2: ['yyy', 10]}
        testobj.patterns = {1: [(1, {'drumtrack': False}, {})], 2: [(1, {'drumtrack': True}, {})]}
        testobj.all_note_tracks = {1: {1: ['...', 'N1', '...', 'N1', '...', '...', '...', '...']},
                                   2: {'d': ['.', '.', 'd', '.', 'd', '.', '.', '.']}}
        testobj.all_notes = {1: {1}, 2: {2}}
        testobj.print_instrument_full(1, opts)
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... N1 ... N1', '... ... ... ...', ['crop_empty'],"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>)\n"
                "called shared.print_or_crop with args"
                " ('... ... ... ...', '... ... ...', ['crop_empty'],"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>)\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_instrument_full(1, opts, stream=out)
        assert outfile.read_text() == "\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... N1 ... N1', '... ... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('... ... ... ...', '... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        with outfile.open('w') as out:
            testobj.print_instrument_full(2, opts, stream=out)
        assert outfile.read_text() == "\n\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('.   .   d   .', '....', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('d   .   .   .', '.   .   .', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        opts['short_format'] = True
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        with outfile.open('w') as out:
            testobj.print_instrument_full(2, opts, stream=out)
        assert outfile.read_text() == "\n"
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args ('..d.d...', '.......', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 441

    def test_print_all_instruments_full(self, monkeypatch, capsys, tmp_path):
        """unittest for RppFile.print_all_instruments_full
        """
        def mock_print(*args):
            print('called shared.print_or_crop with args', args)
            return True
        def mock_print_2(*args):
            print('called shared.print_or_crop with args', args)
            return False
        monkeypatch.setattr(testee.shared, 'print_or_crop', mock_print)
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.total_length = 7
        testobj.instruments = {1: 'xxx', 2: 'yyy'}
        instlist = ['xxx', 'yyy']
        testobj.patterns = {1: [(1, {'drumtrack': False}, {})], 2: [(1, {'drumtrack': True}, {})]}
        testobj.all_note_tracks = {1: {1: ['...', 'N1', '...', 'N1', '...', '...', '...', '...']},
                                   2: {'d': ['.', '.', 'd', '.', 'd', '.', '.', '.']}}
        testobj.all_notes = {1: {1}, 2: {2}}
        testobj.print_all_instruments_full(instlist, opts)
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... N1 ... N1', '... ... ... ...', ['crop_empty'],"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>)\n"
                "called shared.print_or_crop with args"
                " ('.   .   d   .', '.   .   .   .', ['crop_empty'],"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>)\n"
                "called shared.print_or_crop with args"
                " ('... ... ... ...', '... ... ...', ['crop_empty'],"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>)\n"
                "called shared.print_or_crop with args"
                " ('d   .   .   .', '.   .   .', ['crop_empty'],"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>)\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n\ndrums:\n\n\n"
                                       "xxx:\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... N1 ... N1', '... ... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('.   .   d   .', '.   .   .   .', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('... ... ... ...', '... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('d   .   .   .', '.   .   .', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        opts['short_format'] = True
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n\ndrums:\n\n\n"
                                       "xxx:\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... N1 ... N1', '... ... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('..d.', '....', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('... ... ... ...', '... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('d...', '...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        testobj._print_instrument_track_data = mock_print_2
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n\ndrums:\n\n\n"
                                       "xxx:\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called shared.print_or_crop with args"
                " ('... N1 ... N1', '... ... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('..d.', '....', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('... ... ... ...', '... ... ...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n"
                "called shared.print_or_crop with args"
                " ('d...', '...', ['crop_empty'],"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>)\n")
        # 474->471
        # 477


def test_panic_dump(monkeypatch, capsys):
    """unittest for rppreader._panic_dump
    """
    def mock_pprint(*args, **kwargs):
        print('called pprint.pprint with args', args)
    monkeypatch.setattr(testee.pprint, 'pprint', mock_pprint)
    patterns = ['patterns']
    pattern_list = ['pattern_list']
    testee._panic_dump(patterns, pattern_list)
    assert capsys.readouterr().out == ("called pprint.pprint with args (['patterns'],)\n"
                                       "called pprint.pprint with args (['pattern_list'],)\n")

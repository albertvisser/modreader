"""unittests for ./readerapp/midreader.py
"""
from readerapp import midreader as testee


class TestMidiFile:
    """unittests for midreader.MidiFile
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for midreader.MidiFile object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called MidiFile.__init__ with args', args)
        monkeypatch.setattr(testee.MidiFile, '__init__', mock_init)
        testobj = testee.MidiFile()
        assert capsys.readouterr().out == 'called MidiFile.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys):
        """unittest for MidiFile.__init__
        """
        def mock_run(*args, **kwargs):
            print('called subprocess.run with args', args, kwargs)
        def mock_read(self, *args):
            print('called MidiFile.read_trackdata with args', args)
            self.resolution = 5
            self.weirdness = ['xxx']
            return 'trackdata', 'instruments'
        def mock_build(self, *args):
            print('called MidiFile.build_patterndata with args', args)
            return 'patterns', 'patterndata'
        def mock_dedup(self, *args):
            print('called MidiFile.deduplicate_instruments with args', args)
            return {0: ('xxx', 1), 1: ('yyy', 2), 2: ('zzz', 10)}
        monkeypatch.setattr(testee.subprocess, 'run', mock_run)
        monkeypatch.setattr(testee.MidiFile, '_read_trackdata', mock_read)
        monkeypatch.setattr(testee.MidiFile, '_build_patterndata', mock_build)
        monkeypatch.setattr(testee.MidiFile, '_deduplicate_instruments', mock_dedup)
        testobj = testee.MidiFile('filename')
        assert testobj.filename == 'filename'
        assert testobj.weirdness == ['xxx']
        assert testobj.instruments == {0: ('xxx', 1), 1: ('yyy', 2), 2: ('zzz', 10)}
        assert testobj.patterns == 'patterns'
        assert testobj.pattern_lists == 'patterndata'
        assert testobj.nondrums == ['xxx', 'yyy']
        assert testobj.drums == ['zzz (*)']
        assert capsys.readouterr().out == (
                "called subprocess.run with args"
                " (['midicsv', 'filename', '/tmp/filename.csv'],) {'check': False}\n"
                "called MidiFile.read_trackdata with args (PosixPath('/tmp/filename.csv'),)\n"
                "called MidiFile.build_patterndata with args ('trackdata',)\n"
                "called MidiFile.deduplicate_instruments with args ('instruments',)\n")

    def test_read_trackdata(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile._read_trackdata
        """
        outfile = tmp_path / 'testfile'
        outfile.write_text("0, 0, Header, 1, 4, 384\n"
                           "1, 0, Start_track\n"
                           "1, 0, Tempo, 387090\n"
                           "1, 0, Time_signature, 4, 2, 24, 8\n"
                           "1, 86400, End_track\n"
                           "2, 0, Start_track\n"
                           '2, 0, Title_t, "ElecBass"\n'
                           "2, 9216, Control_c, 0, 32, 0\n"
                           "2, 9216, Control_c, 0, 0, 11\n"
                           "2, 9216, Program_c, 0, 4\n"
                           "2, 9216, Note_on_c, 0, 41, 120\n"
                           "2, 9734, Note_off_c, 0, 41, 120\n"
                           "2, 9792, Note_on_c, 0, 41, 120\n"
                           "2, 10310, Note_off_c, 0, 41, 120\n"
                           "2, 10368, Note_on_c, 0, 41, 120\n"
                           "2, 10886, Note_off_c, 0, 41, 120\n"
                           "2, 69120, End_track\n"
                           "3, 0, Start_track\n"
                           '3, 0, Title_t, "Chink"\n'
                           "3, 67968, Control_c, 1, 32, 0\n"
                           "3, 67968, Control_c, 1, 0, 11\n"
                           "3, 67968, Program_c, 1, 34\n"
                           "3, 68544, Note_on_c, 1, 67, 64\n"
                           "3, 68936, Note_off_c, 1, 67, 64\n"
                           "2, 69120, Note_on_c, 1, 69, 64\n"
                           "3, 69470, Note_off_c, 1, 69, 64\n"
                           "3, 86400, End_track\n"
                           "0, 0, End_of_file\n")
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.weirdness = []
        assert testobj._read_trackdata(outfile) == (
                {1: {(9792, 41), (10368, 41), (69120, 69), (9216, 41)}, 2: {(68544, 67)}},
                {1: ['ElecBass', 1], 2: ['Chink', 2]})
        assert testobj.resolution == 384
        assert testobj.weirdness == ['in-track channel change on track 1 at time 69120']
        assert capsys.readouterr().out == ""
        # no lines in csv
        # 56->47    "Title_t" without a name - possible?
        # 64->47    "Note_on_c" with velocity 0

    def test_build_patterndata(self, monkeypatch, capsys):
        """unittest for MidiFile._build_patterndata
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.resolution = 384
        trackdata = {1: {(9792, 41), (10368, 41), (69120, 69), (9216, 41)}, 2: {(68544, 67)}}
        assert testobj._build_patterndata(trackdata) == ({1: [(0, {41: [0, 6, 12]}),
                                                              (1, {69: [16]})],
                                                          2: [(0, {67: [10]})]},
                                                         {1: [(3, 0), (22, 1)], 2: [(22, 0)]})
        assert capsys.readouterr().out == ""

    def test_deduplicate_instruments(self, monkeypatch, capsys):
        """unittest for MidiFile._deduplicate_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        instruments = {1: ['ElecBass', 1], 2: ['Chink', '']}
        assert testobj._deduplicate_instruments(instruments) == {1: ['ElecBass', 1]}
        assert capsys.readouterr().out == ""
        instruments = {1: ['ElecBass', 1], 2: ['ElecBass', 1]}
        assert testobj._deduplicate_instruments(instruments) == {1: ['ElecBass', 1],
                                                                 2: ['ElecBass', 1]}
        assert capsys.readouterr().out == ""
        instruments = {1: ['ElecBass', 1], 2: ['ElecBass', 2]}
        assert testobj._deduplicate_instruments(instruments) == {1: ['ElecBass', 1],
                                                                 2: ['ElecBass', 2]}
        assert capsys.readouterr().out == ""
        instruments = {1: ['ElecBass', 1], 2: ['Chink', 2]}
        assert testobj._deduplicate_instruments(instruments) == {1: ['ElecBass', 1], 2: ['Chink', 2]}
        assert capsys.readouterr().out == ""

    def test_process(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile.process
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
            print('called MidiFile.prepare_print_instruments with args', args)
        def mock_print_gen(*args, **kwargs):
            print('called MidiFile.print_general_data with args', args, kwargs)
        def mock_print_inst(*args):
            print('called MidiFile.print_instrument with args', args)
        def mock_print_inst_full(*args):
            print('called MidiFile.print_instrument_full with args', args)
        def mock_print_all_full(*args, **kwargs):
            print('called MidiFile.print_all_instruments_full with args', args, kwargs)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {1: ['aaa', 1], 2: ['bbb', 2], 3: ['Drums', 10]}
        testobj.prepare_print_instruments = mock_print_prep_inst
        testobj.print_general_data = mock_print_gen
        testobj.print_instrument = mock_print_inst
        testobj.print_instrument_full = mock_print_inst_full
        testobj.print_all_instruments_full = mock_print_all_full
        mainapp = MockApp()
        options = {'continuous': False, 'single_file': True}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called MidiFile.prepare_print_instruments with args ()\n"
                "called ReaderApp.get_general_filename\n"
                "called MidiFile.print_general_data with args"
                f" () {{'full': False, 'stream': <_io.TextIOWrapper name='{tmp_path}/genfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_general_filename\n"
                "called MidiFile.print_all_instruments_full with args"
                " (['aaa', 'bbb', 'Drums'], {'continuous': False, 'single_file': True},"
                f" <_io.TextIOWrapper name='{tmp_path}/genfile' mode='a' encoding='UTF-8'>) {{}}\n")
        options = {'continuous': True, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called MidiFile.prepare_print_instruments with args ()\n"
                "called ReaderApp.get_general_filename\n"
                "called MidiFile.print_general_data with args"
                f" () {{'full': True, 'stream': <_io.TextIOWrapper name='{tmp_path}/genfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called MidiFile.print_instrument_full with args"
                " (1, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called MidiFile.print_instrument_full with args"
                " (2, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'Drums'\n"
                "called MidiFile.print_instrument_full with args"
                " (3, {'continuous': True, 'single_file': False},"
                f" <_io.TextIOWrapper name='{tmp_path}/Drumsfile'"
                " mode='w' encoding='UTF-8'>)\n")
        options = {'continuous': False, 'single_file': False}
        assert testobj.process(mainapp, options) == []
        assert capsys.readouterr().out == (
                "called MidiFile.prepare_print_instruments with args ()\n"
                "called ReaderApp.get_general_filename\n"
                "called MidiFile.print_general_data with args"
                f" () {{'full': False, 'stream': <_io.TextIOWrapper name='{tmp_path}/genfile'"
                " mode='w' encoding='UTF-8'>}\n"
                "called ReaderApp.get_instrument_filename with arg 'aaa'\n"
                "called MidiFile.print_instrument with args"
                f" (1, <_io.TextIOWrapper name='{tmp_path}/aaafile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'bbb'\n"
                "called MidiFile.print_instrument with args"
                f" (2, <_io.TextIOWrapper name='{tmp_path}/bbbfile'"
                " mode='w' encoding='UTF-8'>)\n"
                "called ReaderApp.get_instrument_filename with arg 'Drums'\n"
                "called MidiFile.print_instrument with args"
                f" (3, <_io.TextIOWrapper name='{tmp_path}/Drumsfile'"
                " mode='w' encoding='UTF-8'>)\n")
        # 118 dubbele naam gevonden
        # 132 name in dubbel

    def test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for MidiFile.prepare_print_instruments
        """
        def mock_add(self, *args):
            print('called MidiFile._add_empty_line with args', args)
            self.all_track_notes[args[0]][args[1]].append(['...'])
        def mock_build(self, *args):
            print('called MidiFile._build_pattern_from_notedata with args', args)
            return 'note'
        monkeypatch.setattr(testee.MidiFile, '_add_empty_line', mock_add)
        monkeypatch.setattr(testee.MidiFile, '_build_pattern_from_notedata', mock_build)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {}
        testobj.patterns = {}
        testobj.pattern_lists = {}
        testobj.prepare_print_instruments()
        assert testobj.all_track_notes == {}
        assert testobj.all_notevals == {}
        assert testobj.total_length == 0
        assert capsys.readouterr().out == ""
        testobj.instruments = {1: ['xxx', 1], 2: ['yyy', 10]}
        testobj.patterns = {1: [(0, {1: [0, 3], 2: [1]}), (1, {1: [2]}), (2, {2: [3]})],
                            2: [(0, {1: [0,1, 2, 3]})]}
        testobj.pattern_lists = {1: [(0, 0), (1, 1), (3, 1)], 2: [(0, 0), (1, 0)]}
        testobj.prepare_print_instruments()
        assert testobj.all_track_notes == {1: {1: [['...']], 2: [['...']], 'note': []},
                                           2: {'note': []}}
        assert testobj.all_notevals == {1: {1, 2}, 2: {1}}
        assert testobj.total_length == 0
        assert capsys.readouterr().out == (
                "called MidiFile._build_pattern_from_notedata with args (1, 0, '...', False)\n"
                "called MidiFile._build_pattern_from_notedata with args (1, 1, '...', False)\n"
                "called MidiFile._add_empty_line with args (1, 1, '...')\n"
                "called MidiFile._add_empty_line with args (1, 2, '...')\n"
                "called MidiFile._build_pattern_from_notedata with args (1, 1, '...', False)\n"
                "called MidiFile._build_pattern_from_notedata with args (2, 0, '.', True)\n"
                "called MidiFile._build_pattern_from_notedata with args (2, 0, '.', True)\n")

    def test_build_pattern_from_notedata(self, monkeypatch, capsys):
        """unittest for MidiFile._build_pattern_from_notedata
        """
        def mock_get_inst(*args):
            print('called shared.get_inst_name with args', args)
            return 'inst'
        def mock_get_note(*args):
            print('called shared.get_note_name with args', args)
            return 'note'
        def mock_add(self, *args):
            print('called MidiFile._add_empty_line with args', args)
            self.all_track_notes[args[0]][args[1]].append(['...'])
        monkeypatch.setattr(testee.shared, 'per_line', 4)
        monkeypatch.setattr(testee.shared, 'note2drums', 10)
        monkeypatch.setattr(testee.shared, 'get_inst_name', mock_get_inst)
        monkeypatch.setattr(testee.shared, 'get_note_name', mock_get_note)
        monkeypatch.setattr(testee.MidiFile, '_add_empty_line', mock_add)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.all_track_notes = testee.collections.defaultdict(
            lambda: testee.collections.defaultdict(list))
        testobj.patterns = {1: []}
        testobj.all_notevals = {1: {}}
        assert testobj._build_pattern_from_notedata(1, 2, '.', False) is None
        assert testobj.all_track_notes == {}
        assert capsys.readouterr().out == ("")
        testobj.patterns = {1: [(0, {}), (1, {}), (2, {})]}
        testobj.all_notevals = {1: {}}
        assert testobj._build_pattern_from_notedata(1, 2, '.', False) is None
        assert testobj.all_track_notes == {}
        assert capsys.readouterr().out == ("")

        testobj.patterns = {1: [(0, {}), (1, {}), (2, {3: [0, 4], 4: [1, 2, 6]})]}
        testobj.all_notevals = {1: {2, 3}}
        assert testobj._build_pattern_from_notedata(1, 2, '.', False) == 3
        assert testobj.all_track_notes == {1: {2: [['...']], 3: ['note', '.', '.', '.']}}
        assert capsys.readouterr().out == ("called MidiFile._add_empty_line with args (1, 2, '.')\n"
                                           "called shared.get_note_name with args (3,)\n")
        testobj.all_track_notes = testee.collections.defaultdict(
            lambda: testee.collections.defaultdict(list))
        assert testobj._build_pattern_from_notedata(1, 2, '.', True) == 3
        assert testobj.all_track_notes == {1: {2: [['...']], 3: ['inst', '.', '.', '.']}}
        assert capsys.readouterr().out == ("called MidiFile._add_empty_line with args (1, 2, '.')\n"
                                           "called shared.get_inst_name with args (13,)\n")

    def test_add_empty_line(self, monkeypatch, capsys):
        """unittest for MidiFile._add_empty_event
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.all_track_notes = {1: {2: []}}
        testobj._add_empty_line(1, 2, '.')
        assert testobj.all_track_notes == {1: {2: ['.'] * testee.shared.per_line}}
        assert capsys.readouterr().out == ("")

    def test_print_general_data(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile.print_general_data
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
        testobj.weirdness = []
        testobj.pattern_lists = {}
        testobj.print_general_data(full=True)
        # redirected print output is unfortunately not captured
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'testfile')\n"
                "called shared.build_inst_list with args ([],)\n")
        outfile = tmp_path / 'outfile'
        testobj.weirdness = ['warning', 'message']
        with outfile.open('w') as out:
            testobj.print_general_data(stream=out)
        assert outfile.read_text() == ("header\ninst\nlist\n\nwarning\nmessage\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'testfile')\n"
                "called shared.build_inst_list with args ([],)\n"
                "called shared.build_patt_list with args ()\n")
        testobj.instruments = {1: ['xxx', 1], 2: ['yyy', 10]}
        testobj.pattern_lists = {1: [(0, 0), (1, 1), (3, 1)], 2: [(0, 0), (1, 0)]}
        testobj.weirdness = []
        with outfile.open('w') as out:
            testobj.print_general_data(stream=out)
        assert outfile.read_text() == ("header\ninst\nlist\npatt\nlist\npatt\nlist\npatt\nlist\n")
        assert capsys.readouterr().out == (
                "called shared.build_header with args ('module', 'testfile')\n"
                "called shared.build_inst_list with args"
                " ([(1, 'xxx (chn. 1)'), (2, 'yyy (chn. 10)')],)\n"
                "called shared.build_patt_list with args ()\n"  # waarom 1x leeg er tussen?
                "called shared.build_patt_list with args (1, 'xxx', [1, 2, -1, 2])\n"
                "called shared.build_patt_list with args (2, 'yyy', [1, 1])\n")
        # 214->210  seq == 1 niet mogelijk omdat in de while lus ervoor i tot aan seq wordt opgehoogd

    def test_print_instrument(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile.print_instrument
        """
        def mock_analyze(*args):
            print('called shared.analyze_pitch with args', args)
            return f'N{args[0]}', args[0], ''
        def mock_analyze_2(*args):
            print('called shared.analyze_pitch with args', args)
            return '', args[0], f'message {args[0]}'
        monkeypatch.setattr(testee.shared, 'analyze_pitch', mock_analyze)
        monkeypatch.setattr(testee.shared, 'line_start', '>>> ')
        monkeypatch.setattr(testee.shared, 'per_line', 4)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.instruments = {1: ('xxx', 1), 2: ('drums', 10)}
        testobj.patterns = {1: []}
        testobj.print_instrument(1) == []
        # redirected print output is not captured
        assert capsys.readouterr().out == ""
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_instrument(1, stream=out)
        assert outfile.read_text() == ""
        assert capsys.readouterr().out == ""
        testobj.patterns = {1: [(0, {64: []})]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, stream=out)
        assert outfile.read_text() == "pattern  1:\n\n"
        assert capsys.readouterr().out == ""
        testobj.patterns = {1: [(0, {64: [0, 2, 3], 68: [1]})]}
        with outfile.open('w') as out:
            testobj.print_instrument(1, stream=out)
        assert outfile.read_text() == "pattern  1:\n>>> ... N68 ... ...\n>>> N64 ... N64 N64\n\n"
        assert capsys.readouterr().out == ("called shared.analyze_pitch with args (64, False)\n"
                                           "called shared.analyze_pitch with args (68, False)\n")
        testobj.patterns = {2: [(0, {35: [0, 2, 3], 42: [1]})]}
        with outfile.open('w') as out:
            testobj.print_instrument(2, stream=out)
        assert outfile.read_text() == "pattern  1:\n>>> N35.N35N35\n>>> .N42..\n\n"
        assert capsys.readouterr().out == ("called shared.analyze_pitch with args (35, True)\n"
                                           "called shared.analyze_pitch with args (42, True)\n")
        monkeypatch.setattr(testee.shared, 'analyze_pitch', mock_analyze_2)
        with outfile.open('w') as out:
            testobj.print_instrument(2, stream=out)
        assert outfile.read_text() == "pattern  1:\n>>> .\n>>> ...\n\nmessage 35\nmessage 42\n"
        assert capsys.readouterr().out == ("called shared.analyze_pitch with args (35, True)\n"
                                           "called shared.analyze_pitch with args (42, True)\n")

    def test_print_instrument_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile.print_instrument_full
        """
        def mock_build(*args):
            print('called MidiFile._build_notelist with args', args)
            return ['note', 'list']
        def mock_print(*args):
            print('called MidiFile._print_instrument_track_data with args', args)
            return False
        def mock_print_2(*args):
            print('called MidiFile._print_instrument_track_data with args', args)
            return True
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._build_notelist = mock_build
        testobj._print_instrument_track_data = mock_print
        testobj.total_length = 7
        testobj.instruments = {1: ['xxx', 1], 2: ['yyy', 10]}
        testobj.all_track_notes = {1: {1: ['instrument', 'track', 'notes']},
                                   2: {2: ['drumtrack', 'notes']}}
        testobj.all_notevals = {1: ['inst', 'note', 'vals'], 2: ['drum', 'note', 'vals']}
        testobj.print_instrument_full(1, opts)
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 0, 4,"
                " ('', '... ... ... ...', ' ', False,"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>))\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 4, 8,"
                " ('', '... ... ...', ' ', False,"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>))\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_instrument_full(1, opts, stream=out)
        assert outfile.read_text() == "...\n\n...\n\n"
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 0, 4,"
                " ('', '... ... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 4, 8,"
                " ('', '... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n")
        with outfile.open('w') as out:
            testobj.print_instrument_full(2, opts, stream=out)
        assert outfile.read_text() == ".\n\n.\n\n"
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {2: ['drumtrack', 'notes']}, 0, 4,"
                " ('', '.   .   .   .', '   ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {2: ['drumtrack', 'notes']}, 4, 8,"
                " ('', '.   .   .', '   ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n")
        opts['short_format'] = True
        testobj._print_instrument_track_data = mock_print_2
        with outfile.open('w') as out:
            testobj.print_instrument_full(2, opts, stream=out)
        assert outfile.read_text() == "\n"
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {2: ['drumtrack', 'notes']}, 0, 8,"
                " ('', '.......', '', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n")

    def test_print_all_instruments_full(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile.print_all_instruments_full
        """
        def mock_build(*args):
            print('called MidiFile._build_notelist with args', args)
            if args[1]:
                return ['drums', 'list']
            return ['note', 'list']
        def mock_print(*args):
            print('called MidiFile._print_instrument_track_data with args', args)
            return False
        def mock_print_2(*args):
            print('called MidiFile._print_instrument_track_data with args', args)
            return True
        opts = {'max_events': 4, 'short_format': False, 'crop_empty': False}
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._build_notelist = mock_build
        testobj._print_instrument_track_data = mock_print
        testobj.total_length = 7
        testobj.instruments = {1: ['xxx', 1], 2: ['yyy', 10]}
        instlist = ['xxx', 'yyy']
        testobj.all_track_notes = {1: {1: ['instrument', 'track', 'notes']},
                                   2: {2: ['drumtrack', 'notes']}}
        testobj.all_notevals = {1: ['inst', 'note', 'vals'], 2: ['drum', 'note', 'vals']}
        testobj.print_all_instruments_full(instlist, opts)
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 0, 4,"
                " ('   ', '... ... ... ...', ' ', False,"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 0, 4,"
                " ('   ', '.   .   .   .', '   ', False,"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>))\n"
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 4, 8,"
                " ('   ', '... ... ...', ' ', False,"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 4, 8,"
                " ('   ', '.   .   .', '   ', False,"
                ' <EncodedFile name="<_io.FileIO name=6 mode=\'rb+\' closefd=True>"'
                " mode='r+' encoding='utf-8'>))\n")
        outfile = tmp_path / 'outfile'
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n   ...\n\ndrums:\n   .\n\n\n"
                                       "xxx:\n   ...\n\ndrums:\n   .\n\n\n")
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 0, 4,"
                " ('   ', '... ... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 0, 4,"
                " ('   ', '.   .   .   .', '   ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 4, 8,"
                " ('   ', '... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 4, 8,"
                " ('   ', '.   .   .', '   ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n")
        opts['short_format'] = True
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n   ...\n\ndrums:\n   .\n\n\n"
                                       "xxx:\n   ...\n\ndrums:\n   .\n\n\n")
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 0, 4,"
                " ('   ', '... ... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 0, 4,"
                " ('   ', '....', '', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 4, 8,"
                " ('   ', '... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 4, 8,"
                " ('   ', '...', '', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n")
        testobj._print_instrument_track_data = mock_print_2
        with outfile.open('w') as out:
            testobj.print_all_instruments_full(instlist, opts, stream=out)
        assert outfile.read_text() == ("xxx:\n\ndrums:\n\n\n"
                                       "xxx:\n\ndrums:\n\n\n")
        assert capsys.readouterr().out == (
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 0, 4,"
                " ('   ', '... ... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 0, 4,"
                " ('   ', '....', '', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['inst', 'note', 'vals'], False)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['note', 'list'], {1: ['instrument', 'track', 'notes']}, 4, 8,"
                " ('   ', '... ... ...', ' ', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n"
                "called MidiFile._build_notelist with args (['drum', 'note', 'vals'], True)\n"
                "called MidiFile._print_instrument_track_data with args"
                " (['drums', 'list'], {2: ['drumtrack', 'notes']}, 4, 8,"
                " ('   ', '...', '', False,"
                f" <_io.TextIOWrapper name='{outfile}' mode='w' encoding='UTF-8'>))\n")

    def test_build_notelist(self, monkeypatch, capsys):
        """unittest for MidiFile._build_notelist
        """
        def mock_get(arg):
            print(f'called shared.get_inst_name with arg {arg}')
            return ' xyz'[arg]
        monkeypatch.setattr(testee.shared, 'note2drums', 0)
        monkeypatch.setattr(testee.shared, 'get_inst_name', mock_get)
        monkeypatch.setattr(testee.shared, 'standard_printseq', 'xyz')
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._build_notelist({1, 3, 2}, False) == [3, 2, 1]
        assert capsys.readouterr().out == ""
        assert testobj._build_notelist({1, 3, 2}, True) == [1, 2, 3]
        assert capsys.readouterr().out == ("called shared.get_inst_name with arg 1\n"
                                           "called shared.get_inst_name with arg 2\n"
                                           "called shared.get_inst_name with arg 3\n")

    def test_print_instrument_track_data(self, monkeypatch, capsys, tmp_path):
        """unittest for MidiFile._print_instrument_track_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        outfile = tmp_path / 'outfile'
        notes_to_show = []
        track_notes = {1: ['x', '.', 'x', '.', 'x', '.', '.', 'x'],
                       2: ['y', 'y', 'y', 'y', 'y', 'y', 'y', 'y'],
                       3: ['.', '.', '.', '.', '.', '.', '.', '.'],
                       4: []}
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', False, out)
            assert not testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                            outopts)
        assert outfile.read_text() == ''
        assert capsys.readouterr().out == ""
        notes_to_show = [1, 2]
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', False, out)
            assert testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                        outopts)
        assert outfile.read_text() == ('  x . x .\n'
                                       '  y y y y\n')
        assert capsys.readouterr().out == ""
        notes_to_show = [3]
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', False, out)
            assert testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                        outopts)
        assert outfile.read_text() == '  . . . .\n'
        assert capsys.readouterr().out == ""
        notes_to_show = [4]
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', False, out)
            assert testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                        outopts)
        assert outfile.read_text() == '  \n'
        assert capsys.readouterr().out == ""
        notes_to_show = [1, 2]
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', True, out)
            assert testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                        outopts)
        assert outfile.read_text() == ('  x . x .\n'
                                       '  y y y y\n')
        assert capsys.readouterr().out == ""
        notes_to_show = [3]
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', True, out)
            assert not testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                            outopts)
        assert outfile.read_text() == ''
        assert capsys.readouterr().out == ""
        notes_to_show = [4]
        with outfile.open('w') as out:
            outopts = ('  ', '. . . .', ' ', True, out)
            assert not testobj._print_instrument_track_data(notes_to_show, track_notes, 2, 6,
                                                            outopts)
        assert outfile.read_text() == ''
        assert capsys.readouterr().out == ""

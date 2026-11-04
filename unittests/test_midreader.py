"""unittests for ./readerapp/midreader.py
"""
from readerapp import midreader as testee


def _test_log(monkeypatch, capsys):
    """unittest for midreader.log
    """
    assert testee.log(inp) == "expected_result"
    assert capsys.readouterr().out == ("")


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

    def _test_init(self, monkeypatch, capsys):
        """unittest for MidiFile.__init__
        """
        testobj = testee.MidiFile(filename)
        assert capsys.readouterr().out == ("")

    def _test__read_trackdata(self, monkeypatch, capsys):
        """unittest for MidiFile._read_trackdata
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._read_trackdata() == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__build_patterndata(self, monkeypatch, capsys):
        """unittest for MidiFile._build_patterndata
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._build_patterndata(trackdata) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__deduplicate_instruments(self, monkeypatch, capsys):
        """unittest for MidiFile._deduplicate_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._deduplicate_instruments() == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_process(self, monkeypatch, capsys):
        """unittest for MidiFile.process
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.process(mainapp, options) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_general_data(self, monkeypatch, capsys):
        """unittest for MidiFile.print_general_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_general_data(full=False, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_instrument(self, monkeypatch, capsys):
        """unittest for MidiFile.print_instrument
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_instrument(trackno, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for MidiFile.prepare_print_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.prepare_print_instruments() == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__build_pattern_from_notedata(self, monkeypatch, capsys):
        """unittest for MidiFile._build_pattern_from_notedata
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._build_pattern_from_notedata(trackno, pattnum) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__add_empty_event(self, monkeypatch, capsys):
        """unittest for MidiFile._add_empty_event
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._add_empty_event(trackno, note) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_instrument_full(self, monkeypatch, capsys):
        """unittest for MidiFile.print_instrument_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_instrument_full(trackno, opts, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_all_instruments_full(self, monkeypatch, capsys):
        """unittest for MidiFile.print_all_instruments_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_all_instruments_full(instlist, opts, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__build_notelist(self, monkeypatch, capsys):
        """unittest for MidiFile._build_notelist
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._build_notelist(all_notevals) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__print_instrument_track_data(self, monkeypatch, capsys):
        """unittest for MidiFile._print_instrument_track_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._print_instrument_track_data(notes_to_show, all_track_notes, prefix) == "expected_result"
        assert capsys.readouterr().out == ("")


def _test__analyze_pitch(monkeypatch, capsys):
    """unittest for midreader._analyze_pitch
    """
    assert testee._analyze_pitch(pitch, is_drumtrack) == "expected_result"
    assert capsys.readouterr().out == ("")

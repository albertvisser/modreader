"""unittests for ./readerapp/mmpreader.py
"""
from readerapp import mmpreader as testee


def _test_log(monkeypatch, capsys):
    """unittest for mmpreader.log
    """
    assert testee.log(inp) == "expected_result"
    assert capsys.readouterr().out == ("")


def _test_get_druminst_order(monkeypatch, capsys):
    """unittest for mmpreader.get_druminst_order
    """
    assert testee.get_druminst_order(x) == "expected_result"
    assert capsys.readouterr().out == ("")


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

    def _test_init(self, monkeypatch, capsys):
        """unittest for MMPFile.__init__
        """
        testobj = testee.MMPFile(filename)
        assert capsys.readouterr().out == ("")

    def _test_read(self, monkeypatch, capsys):
        """unittest for MMPFile.read
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.read() == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__read_track(self, monkeypatch, capsys):
        """unittest for MMPFile._read_track
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._read_track(track) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_process(self, monkeypatch, capsys):
        """unittest for MMPFile.process
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.process(mainapp, options) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_general_data(self, monkeypatch, capsys):
        """unittest for MMPFile.print_general_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_general_data(sample_list=None, full=False, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_beat_bassline(self, monkeypatch, capsys):
        """unittest for MMPFile.print_beat_bassline
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_beat_bassline(sample_list, printseq, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_drumtrack(self, monkeypatch, capsys):
        """unittest for MMPFile.print_drumtrack
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_drumtrack(trackname, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_drums(self, monkeypatch, capsys):
        """unittest for MMPFile.print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_drums(sample_list, printseq, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_instrument(self, monkeypatch, capsys):
        """unittest for MMPFile.print_instrument
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_instrument(trackname, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for MMPFile.prepare_print_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.prepare_print_instruments(druminst=None) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_instrument_full(self, monkeypatch, capsys):
        """unittest for MMPFile.print_instrument_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_instrument_full(trackname, opts, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_prepare_print_beat_bassline(self, monkeypatch, capsys):
        """unittest for MMPFile.prepare_print_beat_bassline
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.prepare_print_beat_bassline(sample_list, printseq) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_beat_bassline_full(self, monkeypatch, capsys):
        """unittest for MMPFile.print_beat_bassline_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_beat_bassline_full(printseq, opts, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_prepare_print_drums(self, monkeypatch, capsys):
        """unittest for MMPFile.prepare_print_drums
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.prepare_print_drums(sample_list) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_drums_full(self, monkeypatch, capsys):
        """unittest for MMPFile.print_drums_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_drums_full(sample_list, printseq, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_all_instruments_full(self, monkeypatch, capsys):
        """unittest for MMPFile.print_all_instruments_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_all_instruments_full(instlist, printseq, opts, _out=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

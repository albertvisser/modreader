"""unittests for ./readerapp/rppreader.py
"""
from readerapp import rppreader as testee


def _test_log(monkeypatch, capsys):
    """unittest for rppreader.log
    """
    assert testee.log(inp) == "expected_result"
    assert capsys.readouterr().out == ("")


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

    def _test_init(self, monkeypatch, capsys):
        """unittest for RppFile.__init__
        """
        testobj = testee.RppFile(filename)
        assert capsys.readouterr().out == ("")

    def _test_read(self, monkeypatch, capsys):
        """unittest for RppFile.read
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.read() == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__start_track(self, monkeypatch, capsys):
        """unittest for RppFile._start_track
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._start_track(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__process_name(self, monkeypatch, capsys):
        """unittest for RppFile._process_name
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._process_name(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__start_item(self, monkeypatch, capsys):
        """unittest for RppFile._start_item
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._start_item(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__start_source(self, monkeypatch, capsys):
        """unittest for RppFile._start_source
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._start_source(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__start_data(self, monkeypatch, capsys):
        """unittest for RppFile._start_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._start_data(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__process_event(self, monkeypatch, capsys):
        """unittest for RppFile._process_event
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._process_event(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test__finalize(self, monkeypatch, capsys):
        """unittest for RppFile._finalize
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj._finalize(data) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_process(self, monkeypatch, capsys):
        """unittest for RppFile.process
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.process(mainapp, options) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_general_data(self, monkeypatch, capsys):
        """unittest for RppFile.print_general_data
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_general_data(full=False, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_instrument(self, monkeypatch, capsys):
        """unittest for RppFile.print_instrument
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_instrument(trackno, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_prepare_print_instruments(self, monkeypatch, capsys):
        """unittest for RppFile.prepare_print_instruments
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.prepare_print_instruments() == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_instrument_full(self, monkeypatch, capsys):
        """unittest for RppFile.print_instrument_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_instrument_full(trackno, opts, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")

    def _test_print_all_instruments_full(self, monkeypatch, capsys):
        """unittest for RppFile.print_all_instruments_full
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.print_all_instruments_full(instlist, opts, stream=sys.stdout) == "expected_result"
        assert capsys.readouterr().out == ("")


def _test__panic_dump(monkeypatch, capsys):
    """unittest for rppreader._panic_dump
    """
    assert testee._panic_dump(patterns, pattern_list) == "expected_result"
    assert capsys.readouterr().out == ("")

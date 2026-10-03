"""unittests for ./readerapp/shared.py
"""
import pytest
from readerapp import shared as testee


def test_log(monkeypatch, capsys):
    """unittest for shared.log
    """
    def mock_info(*args):
        print('called logging.info with args', args)
    monkeypatch.setattr(testee.logging, 'info', mock_info)
    testee.log('inp')
    assert capsys.readouterr().out == "called logging.info with args ('inp',)\n"


def test_eventsep():
    """unittest for shared.eventsep
    """
    assert testee.eventsep(False, False) == testee.sep[False]
    assert testee.eventsep(False, True) == testee.sep[False]
    assert testee.eventsep(True, False) == testee.sep_long
    assert testee.eventsep(True, True) == testee.sep[True]


def test_get_note_name():
    """unittest for shared.get_note_name
    """
    assert testee.get_note_name(0) == "C 0"
    assert testee.get_note_name(1) == "C#0"
    assert testee.get_note_name(2) == "D 0"
    assert testee.get_note_name(3) == "D#0"
    assert testee.get_note_name(4) == "E 0"
    assert testee.get_note_name(5) == "F 0"
    assert testee.get_note_name(6) == "F#0"
    assert testee.get_note_name(7) == "G 0"
    assert testee.get_note_name(8) == "G#0"
    assert testee.get_note_name(9) == "A 0"
    assert testee.get_note_name(10) == "A#0"
    assert testee.get_note_name(11) == "B 0"
    assert testee.get_note_name(12) == "C 1"
    assert testee.get_note_name(24) == "C 2"


def test_getnotenum():
    """unittest for shared.getnotenum
    """
    assert testee.getnotenum("C 0") == 0
    assert testee.getnotenum("C 1") == 12
    assert testee.getnotenum("C#1") == 13
    assert testee.getnotenum("D 1") == 14
    assert testee.getnotenum("D#1") == 15
    assert testee.getnotenum("E 1") == 16
    assert testee.getnotenum("F 1") == 17
    assert testee.getnotenum("F#1") == 18
    assert testee.getnotenum("G 1") == 19
    assert testee.getnotenum("G#1") == 20
    assert testee.getnotenum("A 1") == 21
    assert testee.getnotenum("A#1") == 22
    assert testee.getnotenum("B 1") == 23
    assert testee.getnotenum("C 2") == 24


def test_get_inst_name(monkeypatch):
    """unittest for shared.get_inst_name
    """
    monkeypatch.setattr(testee, 'gm_drums', {'xxxx': 'x', 'yyyy': 'yy', 'zzzz': ''})
    assert testee.get_inst_name('xxxx') == "x"
    with pytest.raises(KeyError):
        assert testee.get_inst_name('xxx') == ""
    assert testee.get_inst_name('yyyy') == "y"
    assert testee.get_inst_name('zzzz') == " "


def test_build_header():
    """unittest for shared.build_header
    """
    assert testee.build_header('filetype', 'filename') == ['Details of filetype filename',
                                                           '============================',
                                                           '', 'No description available', '', '']
    assert testee.build_header('filetype', 'filename', text='xxxxxxx') == [
            'Details of filetype filename', '============================', '',
            'Description: xxxxxxx', '', '']


def test_build_inst_list():
    """unittest for shared.build_inst_list
    """
    item_list = [(1, 'aaaa'), (11, 'bbbb')]
    assert testee.build_inst_list(item_list) == ['Instruments:', '',
                                                 '         1 aaaa',
                                                 '        11 bbbb', '']
    assert testee.build_inst_list(item_list, first_line='xxxxx') == ['xxxxx', '',
                                                                     '         1 aaaa',
                                                                     '        11 bbbb', '']


def test_build_patt_header():
    """unittest for shared.build_patt_header
    """
    assert testee.build_patt_header() == ['Patterns per instrument:', '']
    assert testee.build_patt_header(text='xxxx') == ['xxxx', '']


def test_build_patt_list():
    """unittest for shared.build_patt_list
    """
    item_list = ['xxxx', 'yyyy']
    assert testee.build_patt_list(1, '', item_list) == ['         xxxx yyyy ', '']
    assert testee.build_patt_list(1, 'aaaa', item_list) == ['     1 aaaa', '',
                                                            '         xxxx yyyy ', '']
    assert testee.build_patt_list(11, 'aaaa', item_list) == ['    11 aaaa', '',
                                                             '         xxxx yyyy ', '']
    item_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, -1, -1, 12]
    assert testee.build_patt_list(0, 'aaaa', item_list) == ['     0 aaaa', '',
                                                            '          1  2  3  4  5  6  7  8 ',
                                                            '          9 10 11  .  . 12 ', '']

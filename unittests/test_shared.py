"""unittests for ./readerapp/shared.py
"""
import sys
import types
import pytest
from readerapp import shared as testee


def test_eventsep():
    """unittest for shared.eventsep
    """
    assert testee.eventsep(False, False) == testee.sep[False]   # ' '   geen drumtrack, not short
    assert testee.eventsep(False, True) == testee.sep[False]    # ' '   geen drumtrack, short
    assert testee.eventsep(True, False) == testee.sep_long      # '   ' drumtrack, not short
    assert testee.eventsep(True, True) == testee.sep[True]      # ''    drumtrack, short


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


def test_split_up_instruments(capsys):
    """unittest for shared.split_up_instruments
    """
    def mock_list(*args):
        print('called mainapp.list_items with args', args)
        return []
    def mock_list_2(*args):
        print('called mainapp.list_items with args', args)
        return ['aaa', 'bbb']
    mainapp = types.SimpleNamespace(assigned=([], [], ''), list_samples='list_samples',
                                    list_items=mock_list)
    samplenames = []
    assert testee.split_up_instruments(mainapp, samplenames) == ([], [], '')
    assert capsys.readouterr().out == "called mainapp.list_items with args ('list_samples',)\n"

    samplenames = ['aaa', 'bbb']
    assert testee.split_up_instruments(mainapp, samplenames) == ([], [], '')
    assert capsys.readouterr().out == "called mainapp.list_items with args ('list_samples',)\n"

    mainapp.assigned = ([], [], '')
    assert testee.split_up_instruments(mainapp, samplenames) == ([], [], '')
    assert capsys.readouterr().out == "called mainapp.list_items with args ('list_samples',)\n"

    mainapp.list_items = mock_list_2
    assert testee.split_up_instruments(mainapp, samplenames) == ([], [(1, 'aaa'), (2, 'bbb')], '')
    assert capsys.readouterr().out == "called mainapp.list_items with args ('list_samples',)\n"

    mainapp.assigned = (['aaa'], ['a'], 'a')
    assert testee.split_up_instruments(mainapp, samplenames) == ([(1, 'a')],
                                                                 [(1, 'aaa'), (2, 'bbb')], 'a')
    assert capsys.readouterr().out == "called mainapp.list_items with args ('list_samples',)\n"

    mainapp.assigned = (['ccc'], ['x'], 'x')
    samplenames = ['aaa', 'bbb', 'ccc']
    assert testee.split_up_instruments(mainapp, samplenames) == ([(3, 'x')],
                                                                 [(1, 'aaa'), (2, 'bbb')], 'x')
    assert capsys.readouterr().out == "called mainapp.list_items with args ('list_samples',)\n"


def test_add_letter_if_drumsample():
    """unittest for shared.add_letter_if_drumsample
    """
    assert testee.add_letter_if_drumsample(0, '', []) == (1, '', False)
    assert testee.add_letter_if_drumsample(1, 'aaa', []) == (2, 'aaa', False)
    assert testee.add_letter_if_drumsample(1, 'aaa', [(1, 'a')]) == (2, 'aaa', False)
    assert testee.add_letter_if_drumsample(1, 'aaa', [(2, 'a')]) == (2, 'aaa (a)', True)


def test_analyze_pitch(monkeypatch, capsys):
    """unittest for midreader._analyze_pitch
    """
    def mock_get_inst(*args):
        print('called get_inst_name with args', args)
        return 'inst'
    def mock_get_inst_2(*args):
        print('called get_inst_name with args', args)
        return '?'
    def mock_get_inst_3(*args):
        print('called get_inst_name with args', args)
        return 'x'
    def mock_get_note(*args):
        print('called get_note_name with args', args)
        return 'note'
    monkeypatch.setattr(testee, 'note2drums', 3)
    monkeypatch.setattr(testee, 'gm_drums', [('x', 'xxx'), ('x', 'XX'), ('y', 'yyy'), ('?', 'zzz')])
    monkeypatch.setattr(testee, 'standard_printseq', 'xy')
    monkeypatch.setattr(testee, 'get_inst_name', mock_get_inst)
    monkeypatch.setattr(testee, 'get_note_name', mock_get_note)
    assert testee.analyze_pitch(1, False) == ("note", 1, '')
    assert capsys.readouterr().out == ("called get_note_name with args (1,)\n")
    assert testee.analyze_pitch(1, True) == ('inst', '', 'inst not in standard printseq xy')
    assert capsys.readouterr().out == ("called get_inst_name with args (4,)\n")
    monkeypatch.setattr(testee, 'get_inst_name', mock_get_inst_2)
    # -3 is hier gebruikt om de index voor notestr op 0 uit te laten komen
    assert testee.analyze_pitch(-3,  True) == ('?', '', 'no letter found for `xxx`')
    assert capsys.readouterr().out == ("called get_inst_name with args (0,)\n")
    monkeypatch.setattr(testee, 'get_inst_name', mock_get_inst_3)
    assert testee.analyze_pitch(-3,  True) == ('x', 0, '')
    assert capsys.readouterr().out == ("called get_inst_name with args (0,)\n")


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


def test_print_or_crop(capsys):
    """unittest for shared.print_or_crop
    """
    _out = sys.stdout
    assert testee.print_or_crop('called print', '', False, _out)
    assert capsys.readouterr().out == "   called print\n"
    assert testee.print_or_crop('called print', '', True, _out)
    assert capsys.readouterr().out == "   called print\n"
    assert testee.print_or_crop('x', 'x', False, _out)
    assert capsys.readouterr().out == "   x\n"
    assert not testee.print_or_crop('x', 'x', True, _out)
    assert capsys.readouterr().out == ""
    assert testee.print_or_crop('', 'x', False, _out)
    assert capsys.readouterr().out == "   \n"
    assert not testee.print_or_crop('', 'x', True, _out)
    assert capsys.readouterr().out == ""

"""unittests for ./readerapp/main.py
"""
import types
import pytest
from readerapp import main as testee


class MockDatetime(testee.datetime.datetime):
    "stub"
    def today():
        return testee.datetime.datetime(2000, 1, 1)


class MockGui:
    "stub for gui.ReaderGui class"
    def add_buttons_to_column(self, *args):
        print('called ReaderGui.add_buttons_to_column with args', args)
        return ['', 'button']
    def add_button_to_line(self, *args):
        print('called ReaderGui.add_button_to_line with args', args)
    def add_checkbox_to_grid(self, *args):
        print('called ReaderGui.add_checkbox_to_grid with args', args)
        return 'checkbox'
    def add_grid_to_line(self, *args):
        print('called ReaderGui.add_grid_to_line with args', args)
        return 'grid'
    def add_item_to_selector(self, *args):
        print('called ReaderGui.add_item_to_selector with args', args)
    def add_list_to_column(self, *args):
        print('called ReaderGui.add_list_to_column with args', args)
        return 'listbox'
    def add_selector_to_line(self, *args):
        print('called ReaderGui.add_selector_to_line with args', args)
        return 'selector'
    def add_spinbox_to_grid(self, *args):
        print('called ReaderGui.add_spinbox_to_grid with args', args)
        return 'spinbox'
    def add_textfield_to_line(self, *args):
        print('called ReaderGui.add_textfield_to_line with args', args)
        return 'textfield'
    def add_text_to_column(self, *args):
        print('called ReaderGui.add_text_to_column with args', args)
    def add_text_to_line(self, *args):
        print('called ReaderGui.add_text_to_line with args', args)
    def clear_listbox(self, *args):
        print('called ReaderGui.clear_listbox with args', args)
    def clear_list_selection(self, *args):
        print('called ReaderGui.clear_list_selection with args', args)
    def close(self):
        print("called ReaderGui.close")
    def create_action(self, *args):
        print('called ReaderGui.create_action with args', args)
    def create_dummy_sampleitem(self, *args):
        print('called ReaderGui.create_dummy_sampleitem with args', args)
    def enable_field(self, *args):
        print('called ReaderGui.enable_field with args', args)
    def end_column(self, *args):
        print('called ReaderGui.end_column with args', args)
    def end_screen_line(self, *args, **kwargs):
        print('called ReaderGui.end_screen_line with args', args, kwargs)
    def ensure_item_visible(self, *args):
        print('called ReaderGui.ensure_item_visible with args', args)
    def finalize_screen(self, *args):
        print('called ReaderGui.finalize_screen with args', args)
    def get_checkbox_value(self, *args):
        print('called ReaderGui.get_checkbox_value with args', args)
        return False
    def get_directory(self, *args):
        print('called ReaderGui.get_directory with args', args)
        return ''
    def get_filename_to_open(self, *args):
        print('called ReaderGui.get_filename_to_open with args', args)
        return ''
    def get_list_itemcount(self, *args):
        print('called ReaderGui.get_list_itemcount with args', args)
        return 0
    def get_listitem_text(self, *args):
        print('called ReaderGui.get_listitem_text with args', args)
        return args[1]  # 'text'
    def get_list_itemtexts(self, *args):
        print('called ReaderGui.get_list_itemtexts with args', args)
        return []  # 'item', 'texts']
    def get_list_selected_item(self, *args):
        print('called ReaderGui.get_list_selected_item with args', args)
        return ''
    def get_list_selection(self, *args):
        print('called ReaderGui.get_list_selection with args', args)
        return []  # 'item', 'list']
    def get_selected_rowindex(self, *args):
        print('called ReaderGui.get_selected_rowindex with args', args)
        return 0
    def get_selector_text(self, *args):
        print('called ReaderGui.get_selector_text with args', args)
        return ''
    def get_spinbox_value(self, *args):
        print('called ReaderGui.get_spinbox_value with args', args)
        return 0
    def get_textfield_value(self, *args):
        print('called ReaderGui.get_textfield_value with args', args)
        return ''
    def get_text_from_user(self, *args, **kwargs):
        print('called ReaderGui.get_text_from_user with args', args, kwargs)
        return ''
    def go(self):
        print('called ReaderGui.go')
    def insert_listitem(self, *args):
        print('called readerGui.insert_listitem with args', args)
    def populate_listbox(self, *args):
        print('called ReaderGui.populate_listbox with args', args)
    def remove_from_list_by_index(self, *args):
        print('called ReaderGui.remove_from_list_by_index with args', args)
        return f'item-{args[1]}'
    def remove_from_list_by_item(self, *args):
        print('called ReaderGui.remove_from_list_by_item with args', args)
        return f'item-{args[1]}'
    def select_item(self, *args):
        print('called ReaderGui.select_item with args', args)
    def set_focus_to(self, *args):
        print('called ReaderGui.set_focus_to with args', args)
    def set_listitem_text(self, *args):
        print('called ReaderGui.set_listitem_text with args', args)
        return args[2]
    def set_list_selected_item(self, *args):
        print('called ReaderGui.set_list_selected_item with args', args)
    def set_selector_text(self, *args):
        print('called ReaderGui.set_selector_text with args', args)
    def set_textfield_value(self, *args):
        print('called ReaderGui.set_textfield_value with args', args)
    def show_message(self, *args):
        print('called ReaderGui.show_message with args', args)
    def start_column(self, *args):
        print('called ReaderGui.start_column with args', args)
        return 'column'
    def start_screen_line(self, *args, **kwargs):
        print('called ReaderGui.start_screen_line with args', args, kwargs)
        return 'line'
    def unselect_selected_listitems(self, *args):
        print('called ReaderGui.unselect_selected_listitems with args', args)
    def set_waiting_cursor(self):
        print('called Gui.set_waiting_cursor')
    def unset_waiting_cursor(self):
        print('called Gui.unset_waiting_cursor')
    def start_output_dialog(self):
        print('called ReaderGui.start_output_dialog')
        return 'dialog'
    def add_page_to_dialog(self, *args):
        print('called ReaderGui.add_page_to_dialog with args', args)
        return 'page'
    def add_text_to_page(self, *args):
        print('called ReaderGui.add_text_to_page with args', args)
    def send_dialog(self, *args):
        print('called ReaderGui.send_dialog with args', args)


def test_waiting_cursor(capsys):
    """unittest for main.waiting_cursor
    """
    class MockGui:
        "stub"
        def set_waiting_cursor(self):
            print('called Gui.set_waiting_cursor')
        def unset_waiting_cursor(self):
            print('called Gui.unset_waiting_cursor')
    def mock_func(arg):
        print('called func with arg', arg)
    result = testee.waiting_cursor(mock_func)
    self = types.SimpleNamespace(gui=MockGui())
    result(self)
    assert capsys.readouterr().out == ("called Gui.set_waiting_cursor\n"
                                       f"called func with arg {self}\n"
                                       "called Gui.unset_waiting_cursor\n")


class TestReader:
    """unittests for main.Reader
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for main.Reader object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called Reader.__init__ with args', args)
        monkeypatch.setattr(testee.Reader, '__init__', mock_init)
        testobj = testee.Reader()
        testobj.ask_modfile = 'ask_modfile'
        testobj.list_samples = 'list_samples'
        testobj.mark_samples = 'mark_samples'
        testobj.dest = 'destfield'
        testobj.title = 'qqlq'
        testobj.gui = MockGui()
        assert capsys.readouterr().out == 'called Reader.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys, tmp_path):
        """unittest for Reader.__init__
        """
        def mock_init(self, *args):
            print('called ReaderGui.__init__ with args', args)
        def mock_create(self):
            print('called Reader.create_screen')
        def mock_create_keys(self):
            print('called Reader.create_shortcuts')
        monkeypatch.setattr(testee.gui.ReaderGui, '__init__', mock_init)
        monkeypatch.setattr(testee, 'mru_filename', tmp_path / 'mru_files')
        monkeypatch.setattr(testee.shared, 'basedir', tmp_path / 'basedir')
        monkeypatch.setattr(testee.Reader, 'create_screen', mock_create)
        monkeypatch.setattr(testee.Reader, 'create_shortcuts', mock_create_keys)
        testobj = testee.Reader()
        assert testobj.loaded is None
        assert testobj.drums == []
        assert testobj.nondrums == []
        assert testobj.filenaam == ''
        assert testobj.title == 'ModReaderGui'
        assert isinstance(testobj.gui, testee.gui.ReaderGui)
        assert testobj._mru_items == []
        assert testobj.newdir == f'{tmp_path}/basedir'
        assert capsys.readouterr().out == (
                f"called ReaderGui.__init__ with args ({testobj}, 'ModReaderGui')\n"
                "called Reader.create_screen\n"
                "called Reader.create_shortcuts\n")
        testee.mru_filename.write_text('xxx\nyyy\n')
        testobj = testee.Reader()
        assert testobj.loaded is None
        assert testobj.drums == []
        assert testobj.nondrums == []
        assert testobj.filenaam == ''
        assert testobj.title == 'ModReaderGui'
        assert isinstance(testobj.gui, testee.gui.ReaderGui)
        assert testobj._mru_items == ['xxx', 'yyy']
        assert testobj.newdir == f'{tmp_path}/basedir'
        assert capsys.readouterr().out == (
                f"called ReaderGui.__init__ with args ({testobj}, 'ModReaderGui')\n"
                "called Reader.create_screen\n"
                "called Reader.create_shortcuts\n")

    def test_create_screen(self, monkeypatch, capsys):
        """unittest for Reader.create_screen
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._mru_items = ['x']
        testobj.create_screen()
        assert testobj.ask_modfile == 'selector'
        assert testobj.list_samples == 'listbox'
        assert testobj.mark_samples == 'listbox'
        assert testobj.remove_button == 'button'
        assert testobj.dest == 'textfield'
        assert testobj.check_full == 'checkbox'
        assert testobj.max_events == 'spinbox'
        assert testobj.check_nonempty == 'checkbox'
        assert testobj.check_align == 'checkbox'
        assert testobj.check_allinone == 'checkbox'
        assert capsys.readouterr().out == (
            "called ReaderGui.start_screen_line with args () {'first': True}\n"
            "called ReaderGui.add_selector_to_line with args"
            f" ('line', 'Select module file:', ['x'], {testobj.namechange})\n"
            "called ReaderGui.add_button_to_line with args"
            f" ('line', '&Browse', {testobj.find_file})\n"
            "called ReaderGui.end_screen_line with args ('line',) {}\n"
            "called ReaderGui.start_screen_line with args () {}\n"
            f"called ReaderGui.add_button_to_line with args"
            f" ('line', '&Load module', {testobj.load_module})\n"
            "called ReaderGui.end_screen_line with args ('line',) {}\n"
            "called ReaderGui.start_screen_line with args () {}\n"
            "called ReaderGui.add_text_to_line with args ('line', 'Select + Move drum samples:')\n"
            "called ReaderGui.end_screen_line with args ('line',) {}\n"
            "called ReaderGui.start_screen_line with args () {}\n"
            "called ReaderGui.start_column with args ('line', 9)\n"
            "called ReaderGui.add_text_to_column with args"
            " ('column', 'Reorder\\nremaining\\ninstruments:')\n"
            "called ReaderGui.add_buttons_to_column with args"
            f" ('column', [('Move U&p', {testobj.move_inst_up}),"
            f" ('Move D&own', {testobj.move_inst_down})])\n"
            "called ReaderGui.end_column with args ('column', 'line')\n"
            "called ReaderGui.start_column with args ('line', None)\n"
            "called ReaderGui.add_list_to_column with args ('column',)\n"
            "called ReaderGui.end_column with args ('column', 'line', None)\n"
            "called ReaderGui.start_column with args ('line',)\n"
            "called ReaderGui.add_buttons_to_column with args"
            f" ('column', [('→', {testobj.move_to_right}), ('←', {testobj.move_to_left})])\n"
            "called ReaderGui.end_column with args ('column', 'line')\n"
            "called ReaderGui.start_column with args ('line', None)\n"
            "called ReaderGui.add_list_to_column with args ('column',)\n"
            "called ReaderGui.end_column with args ('column', 'line', None)\n"
            "called ReaderGui.start_column with args ('line', 9)\n"
            "called ReaderGui.add_text_to_column with args ('column', 'Reorder\\ndrum samples:')\n"
            "called ReaderGui.add_buttons_to_column with args"
            f" ('column', [('Move &Up', {testobj.move_drum_up}),"
            f" ('Move &Down', {testobj.move_drum_down}), ('&Assign letter', {testobj.assign}),"
            f" ('&Remove', {testobj.remove})])\n"
            "called ReaderGui.enable_field with args ('button', False)\n"
            "called ReaderGui.end_column with args ('column', 'line')\n"
            "called ReaderGui.end_screen_line with args ('line',) {}\n"
            "called ReaderGui.start_screen_line with args () {}\n"
            "called ReaderGui.add_text_to_line with args ('line', 'Destination directory:')\n"
            "called ReaderGui.add_textfield_to_line with args"
            " ('line', '/home/albert/magiokis/data/transcripts')\n"
            "called ReaderGui.add_button_to_line with args"
            f" ('line', 'Cha&nge', {testobj.change_dest})\n"
            "called ReaderGui.end_screen_line with args ('line',) {}\n"
            "called ReaderGui.start_screen_line with args () {}\n"
            "called ReaderGui.add_grid_to_line with args ('line',)\n"
            "called ReaderGui.add_checkbox_to_grid with args"
            " ('grid', 0, 0, 'Show as continual timeline')\n"
            "called ReaderGui.add_spinbox_to_grid with args"
            " ('grid', 0, 1, 32, 8, 'Break up in max.', 'events ')\n"
            "called ReaderGui.add_checkbox_to_grid with args"
            " ('grid', 0, 2, 'Crop empty tracks')\n"
            "called ReaderGui.add_checkbox_to_grid with args"
            " ('grid', 1, 1, 'Align drumtracks with instruments')\n"
            "called ReaderGui.add_checkbox_to_grid with args ('grid', 1, 2, 'All in one file')\n"
            "called ReaderGui.end_screen_line with args ('line',) {}\n"
            "called ReaderGui.start_screen_line with args () {}\n"
            "called ReaderGui.add_button_to_line with args"
            f" ('line', '&Create transcription files', {testobj.create_files})\n"
            "called ReaderGui.add_button_to_line with args"
            f" ('line', '&Output to screen', {testobj.show_output})\n"
            "called ReaderGui.add_button_to_line"
            f" with args ('line', 'E&xit', {testobj.exit})\n"
            "called ReaderGui.end_screen_line with args ('line',) {'last': True}\n"
            "called ReaderGui.finalize_screen with args ('selector',)\n")

    def test_create_shortcuts(self, monkeypatch, capsys):
        """unittest for Reader.create_shortcuts
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.create_shortcuts()
        assert testobj.helpitems == ['Use Alt with the underscored letters or',
                                     'Ctrl+Home\t\tActivate filename field',
                                     'Ctrl+F\t\tSelect a file',
                                     'Ctrl+O\t\tLoad indicated module',
                                     'Ctrl+L\t\tActivate left listbox',
                                     'Ctrl+Right\t\tMove sample to right listbox',
                                     'Ctrl+R\t\tActivate right listbox',
                                     'Ctrl+Left\t\tMove sample to left listbox',
                                     'Ctrl+Up\t\tMove sample up in left list',
                                     'Ctrl+Down\t\tMove sample down in left list',
                                     'Ctrl+Shift+Up\tMove sample up in right list',
                                     'Ctrl+Shift+Down\tMove sample down in right list',
                                     'F2\t\tAssign letter(s) to sample',
                                     'Del\t\tDelete dummy sample',
                                     'Ctrl+T\t\tFocus transcription options',
                                     'Ctrl+G\t\tCreate transcription files',
                                     'Ctrl+S\t\tOutput to screen',
                                     'Ctrl+Q\t\tQuit the application',
                                     'F1\t\tShow this screen']
        assert testobj.actionlist == (
            ('Activate filename field', 'Ctrl+Home', testobj.activate_filename),
            ('Select a file', 'Ctrl+F', testobj.find_file),
            ('Load indicated module', 'Ctrl+O', testobj.load_module),
            ('Activate left listbox', 'Ctrl+L', testobj.activate_left),
            ('Move sample to right listbox', 'Ctrl+Right', testobj.move_to_right),
            ('Activate right listbox', 'Ctrl+R', testobj.activate_right),
            ('Move sample to left listbox', 'Ctrl+Left', testobj.move_to_left),
            ('Move sample up in left list', 'Ctrl+Up', testobj.move_inst_up),
            ('Move sample down in left list', 'Ctrl+Down', testobj.move_inst_down),
            ('Move sample up in right list', 'Ctrl+Shift+Up', testobj.move_drum_up),
            ('Move sample down in right list', 'Ctrl+Shift+Down', testobj.move_drum_down),
            ('Assign letter(s) to sample', 'F2', testobj.assign),
            ('Delete dummy sample', 'Del', testobj.remove),
            ('Focus transcription options', 'Ctrl+T', testobj.options),
            ('Create transcription files', 'Ctrl+G', testobj.create_files),
            ('Output to screen', 'Ctrl+S', testobj.show_output),
            ('Quit the application', 'Ctrl+Q', testobj.exit),
            ('Show this screen', 'F1', testobj.help))
        assert capsys.readouterr().out == (
            "called ReaderGui.create_action with args"
            f" ('Activate filename field', 'Ctrl+Home', {testobj.activate_filename})\n"
            "called ReaderGui.create_action with args"
            f" ('Select a file', 'Ctrl+F', {testobj.find_file})\n"
            "called ReaderGui.create_action with args"
            f" ('Load indicated module', 'Ctrl+O', {testobj.load_module})\n"
            "called ReaderGui.create_action with args"
            f" ('Activate left listbox', 'Ctrl+L', {testobj.activate_left})\n"
            "called ReaderGui.create_action with args"
            f" ('Move sample to right listbox', 'Ctrl+Right', {testobj.move_to_right})\n"
            "called ReaderGui.create_action with args"
            f" ('Activate right listbox', 'Ctrl+R', {testobj.activate_right})\n"
            "called ReaderGui.create_action with args"
            f" ('Move sample to left listbox', 'Ctrl+Left', {testobj.move_to_left})\n"
            "called ReaderGui.create_action with args"
            f" ('Move sample up in left list', 'Ctrl+Up', {testobj.move_inst_up})\n"
            "called ReaderGui.create_action with args"
            f" ('Move sample down in left list', 'Ctrl+Down', {testobj.move_inst_down})\n"
            "called ReaderGui.create_action with args"
            f" ('Move sample up in right list', 'Ctrl+Shift+Up', {testobj.move_drum_up})\n"
            "called ReaderGui.create_action with args"
            f" ('Move sample down in right list', 'Ctrl+Shift+Down', {testobj.move_drum_down})\n"
            "called ReaderGui.create_action with args"
            f" ('Assign letter(s) to sample', 'F2', {testobj.assign})\n"
            "called ReaderGui.create_action with args"
            f" ('Delete dummy sample', 'Del', {testobj.remove})\n"
            "called ReaderGui.create_action with args"
            f" ('Focus transcription options', 'Ctrl+T', {testobj.options})\n"
            "called ReaderGui.create_action with args"
            f" ('Create transcription files', 'Ctrl+G', {testobj.create_files})\n"
            "called ReaderGui.create_action with args"
            f" ('Output to screen', 'Ctrl+S', {testobj.show_output})\n"
            "called ReaderGui.create_action with args"
            f" ('Quit the application', 'Ctrl+Q', {testobj.exit})\n"
            "called ReaderGui.create_action with args"
            f" ('Show this screen', 'F1', {testobj.help})\n")

    def test_run(self, monkeypatch, capsys):
        """unittest for Reader.run
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.run()
        assert capsys.readouterr().out == "called ReaderGui.go\n"

    def test_activate_filename(self, monkeypatch, capsys):
        """unittest for Reader.activate_filename
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.activate_filename()
        assert capsys.readouterr().out == (
                "called ReaderGui.set_focus_to with args ('ask_modfile',)\n")

    def test_namechange(self, monkeypatch, capsys):
        """unittest for Reader.namechange
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.namechange()
        assert capsys.readouterr().out == (
                "called ReaderGui.clear_listbox with args ('list_samples',)\n"
                "called ReaderGui.clear_listbox with args ('mark_samples',)\n")

    def test_find_file(self, monkeypatch, capsys):
        """unittest for Reader.find_file
        """
        def mock_get_open(*args):
            print('called ReaderGui.get_filename_to_open with args', args)
            return 'filename'
        def mock_get_text(*args):
            print('called ReaderGui.get_selector_text with args', args)
            return 'xxx'
        monkeypatch.setattr(testee, 'MRU_MAX_ITEMS', 9)
        monkeypatch.setattr(testee.shared, 'location', 'qqqq')
        monkeypatch.setattr(testee.shared, 'known_files', ['zzz'])
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._mru_items = []
        testobj.find_file()
        assert testobj._mru_items == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.get_filename_to_open with args"
                " ('Open File', 'qqqq', 'Known files (*.zzz)')\n")
        testobj.gui.get_filename_to_open = mock_get_open
        testobj.find_file()
        assert testobj._mru_items == ['filename']
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.get_filename_to_open with args"
                " ('Open File', 'qqqq', 'Known files (*.zzz)')\n"
                "called ReaderGui.set_selector_text with args ('ask_modfile', 'filename')\n"
                "called ReaderGui.add_item_to_selector with args ('ask_modfile', 'filename')\n")
        testobj.gui.get_selector_text = mock_get_text
        testobj.find_file()
        assert testobj._mru_items == ['filename']
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.get_filename_to_open with args"
                " ('Open File', 'xxx', 'Known files (*.zzz)')\n"
                "called ReaderGui.set_selector_text with args ('ask_modfile', 'filename')\n")
        testobj.find_file()
        assert testobj._mru_items == ['filename']
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.get_filename_to_open with args"
                " ('Open File', 'xxx', 'Known files (*.zzz)')\n"
                "called ReaderGui.set_selector_text with args ('ask_modfile', 'filename')\n")
        testobj._mru_items = ['.'] * 9
        testobj.find_file()
        assert testobj._mru_items == ['filename'] + ['.'] * 8
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.get_filename_to_open with args"
                " ('Open File', 'xxx', 'Known files (*.zzz)')\n"
                "called ReaderGui.set_selector_text with args ('ask_modfile', 'filename')\n"
                "called ReaderGui.add_item_to_selector with args ('ask_modfile', 'filename')\n")

    def test_load_module(self, monkeypatch, capsys, tmp_path):
        """unittest for Reader.load_module
        """
        class MockReader:
            "stub"
            nondrums = []
            drums = []
            def __init__(self, pad):
                print(f"called XxxReader with arg '{pad}'")
        class MockReader2:
            "stub"
            nondrums = []
            drums = []
            def __init__(self, pad):
                print(f"called XxxReader with arg '{pad}'")
                raise FileNotFoundError("[Errno 2] No such file or directory: 'midicsv'")
        class MockReader3:
            "stub"
            nondrums = []
            drums = []
            def __init__(self, pad):
                print(f"called XxxReader with arg '{pad}'")
                raise FileNotFoundError("[Errno 2] No such file or directory: 'lmms'")
        class MockReader4:
            "stub"
            nondrums = []
            drums = []
            def __init__(self, pad):
                print(f"called XxxReader with arg '{pad}'")
                raise FileNotFoundError("[Errno 2] No such file or directory: 'xxxx'")
        def mock_get(*args):
            print('called ReaderGui.get_selector_text with args', args)
            return str(modfile)
        testobj = self.setup_testobj(monkeypatch, capsys)
        monkeypatch.setattr(testee, 'readers', {'xxx': MockReader})
        monkeypatch.setattr(testee.shared, 'basedir', testee.pathlib.Path('mockbase'))
        monkeypatch.setattr(testee.shared, 'known_files', ['xxx', 'XXX'])
        testobj.load_module()
        assert not hasattr(testobj, 'loaded')
        assert not hasattr(testobj, 'nondrums')
        assert not hasattr(testobj, 'drums')
        assert not hasattr(testobj, 'usedtohave')
        assert not hasattr(testobj, 'newdir')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'You need to provide a filename')\n")
        modfile = tmp_path / 'xxx.yyy'
        monkeypatch.setattr(testobj.gui, 'get_selector_text', mock_get)
        testobj.load_module()
        assert not hasattr(testobj, 'loaded')
        assert not hasattr(testobj, 'nondrums')
        assert not hasattr(testobj, 'drums')
        assert not hasattr(testobj, 'usedtohave')
        assert not hasattr(testobj, 'newdir')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'File does not exist')\n")
        modfile.touch()
        testobj.load_module()
        assert not hasattr(testobj, 'loaded')
        assert not hasattr(testobj, 'nondrums')
        assert not hasattr(testobj, 'drums')
        assert not hasattr(testobj, 'usedtohave')
        assert not hasattr(testobj, 'newdir')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'Unknown extension for module')\n")

        modfile = tmp_path / 'yyy.xxx'
        modfile.touch()
        monkeypatch.setattr(testee, 'readers', {'xxx': MockReader2})
        # breakpoint()
        testobj.load_module()
        # assert isinstance(testobj.loaded, MockReader2)
        # assert testobj.nondrums == []
        # assert testobj.drums == []
        # assert testobj.usedtohave == {}
        # assert testobj.newdir == 'mockbase/yyy'
        assert capsys.readouterr().out == (
            "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
            "called Gui.set_waiting_cursor\n"
            f"called XxxReader with arg '{tmp_path}/yyy.xxx'\n"
            # "called ReaderGui.clear_listbox with args ('list_samples',)\n"
            # "called ReaderGui.populate_listbox with args ('list_samples', [])\n"
            # "called ReaderGui.clear_listbox with args ('mark_samples',)\n"
            # "called ReaderGui.set_textfield_value with args ('destfield', 'mockbase/yyy')\n"
            "called Gui.unset_waiting_cursor\n"
            "called ReaderGui.show_message with args"
            " ('qqlq', \"Can't read midi files. Please install the Python package 'midicsv'\")\n")

        monkeypatch.setattr(testee, 'readers', {'xxx': MockReader3})
        testobj.load_module()
        # assert isinstance(testobj.loaded, MockReader3)
        # assert testobj.nondrums == []
        # assert testobj.drums == []
        # assert testobj.usedtohave == {}
        # assert testobj.newdir == 'mockbase/yyy'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called Gui.set_waiting_cursor\n"
                f"called XxxReader with arg '{tmp_path}/yyy.xxx'\n"
                # "called ReaderGui.clear_listbox with args ('list_samples',)\n"
                # "called ReaderGui.populate_listbox with args ('list_samples', [])\n"
                # "called ReaderGui.clear_listbox with args ('mark_samples',)\n"
                # "called ReaderGui.set_textfield_value with args ('destfield', 'mockbase/yyy')\n"
                "called Gui.unset_waiting_cursor\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', \"Can't read packed LMMS files. Please install the LMMS program\")\n")

        monkeypatch.setattr(testee, 'readers', {'xxx': MockReader4})
        with pytest.raises(FileNotFoundError):
            testobj.load_module()
        # assert isinstance(testobj.loaded, MockReader3)
        # assert testobj.nondrums == []
        # assert testobj.drums == []
        # assert testobj.usedtohave == {}
        # assert testobj.newdir == 'mockbase/yyy'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called Gui.set_waiting_cursor\n"
                f"called XxxReader with arg '{tmp_path}/yyy.xxx'\n"
                # "called ReaderGui.clear_listbox with args ('list_samples',)\n"
                # "called ReaderGui.populate_listbox with args ('list_samples', [])\n"
                # "called ReaderGui.clear_listbox with args ('mark_samples',)\n"
                # "called ReaderGui.set_textfield_value with args ('destfield', 'mockbase/yyy')\n"
                "called Gui.unset_waiting_cursor\n")

        monkeypatch.setattr(testee, 'readers', {'xxx': MockReader})
        testobj.load_module()
        assert isinstance(testobj.loaded, MockReader)
        assert testobj.nondrums == []
        assert testobj.drums == []
        assert testobj.usedtohave == {}
        assert testobj.newdir == 'mockbase/yyy'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called Gui.set_waiting_cursor\n"
                f"called XxxReader with arg '{tmp_path}/yyy.xxx'\n"
                "called ReaderGui.clear_listbox with args ('list_samples',)\n"
                "called ReaderGui.populate_listbox with args ('list_samples', [])\n"
                "called ReaderGui.clear_listbox with args ('mark_samples',)\n"
                "called ReaderGui.set_textfield_value with args ('destfield', 'mockbase/yyy')\n"
                "called Gui.unset_waiting_cursor\n")

        testobj = self.setup_testobj(monkeypatch, capsys)
        monkeypatch.setattr(testobj.gui, 'get_selector_text', mock_get)
        modfile = tmp_path / 'yyy.XXX'
        modfile.touch()
        MockReader.nondrums = ['aaa', 'bbb']
        testobj.load_module()
        assert testobj.nondrums == ['aaa', 'bbb']
        assert testobj.drums == []
        assert testobj.usedtohave == {}
        assert testobj.newdir == 'mockbase/yyy'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called Gui.set_waiting_cursor\n"
                f"called XxxReader with arg '{tmp_path}/yyy.XXX'\n"
                "called ReaderGui.clear_listbox with args ('list_samples',)\n"
                "called ReaderGui.populate_listbox with args ('list_samples', ['aaa', 'bbb'])\n"
                "called ReaderGui.clear_listbox with args ('mark_samples',)\n"
                "called ReaderGui.set_textfield_value with args ('destfield', 'mockbase/yyy')\n"
                "called Gui.unset_waiting_cursor\n")

        testobj = self.setup_testobj(monkeypatch, capsys)
        monkeypatch.setattr(testobj.gui, 'get_selector_text', mock_get)
        modfile = tmp_path / 'yyy.xXx'
        modfile.touch()
        MockReader.drums = ['ppp', 'qqq']
        testobj.load_module()
        assert testobj.nondrums == ['aaa', 'bbb']
        assert testobj.drums == ['ppp', 'qqq']
        assert testobj.usedtohave == {}
        assert testobj.newdir == 'mockbase/yyy'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selector_text with args ('ask_modfile',)\n"
                "called Gui.set_waiting_cursor\n"
                f"called XxxReader with arg '{tmp_path}/yyy.xXx'\n"
                "called ReaderGui.clear_listbox with args ('list_samples',)\n"
                "called ReaderGui.populate_listbox with args ('list_samples', ['aaa', 'bbb'])\n"
                "called ReaderGui.clear_listbox with args ('mark_samples',)\n"
                "called ReaderGui.populate_listbox with args ('mark_samples', ['ppp', 'qqq'])\n"
                "called ReaderGui.set_textfield_value with args ('destfield', 'mockbase/yyy')\n"
                "called Gui.unset_waiting_cursor\n")

    def test_activate_left(self, monkeypatch, capsys):
        """unittest for Reader.activate_left
        """
        def mock_get(*args):
            print('called ReaderGui.get_list_selected_item with args', args)
            return 'item'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.activate_left()
        assert capsys.readouterr().out == (
                # "called ReaderGui.get_list_selected_item with args ('list_samples',)\n"
                "called ReaderGui.set_focus_to with args ('list_samples',)\n")
        testobj.gui.get_list_selected_item = mock_get
        testobj.activate_left()
        assert capsys.readouterr().out == (
                # "called ReaderGui.get_list_selected_item with args ('list_samples',)\n"
                # "called ReaderGui.set_list_selected_item with args ('list_samples', 'item')\n"
                "called ReaderGui.set_focus_to with args ('list_samples',)\n")

    def test_activate_right(self, monkeypatch, capsys):
        """unittest for Reader.activate_right
        """
        def mock_get(*args):
            print('called ReaderGui.get_list_selected_item with args', args)
            return 'item'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.activate_right()
        assert capsys.readouterr().out == (
                # "called ReaderGui.get_list_selected_item with args ('mark_samples',)\n"
                "called ReaderGui.set_focus_to with args ('mark_samples',)\n")
        testobj.gui.get_list_selected_item = mock_get
        testobj.activate_right()
        assert capsys.readouterr().out == (
                # "called ReaderGui.get_list_selected_item with args ('mark_samples',)\n"
                # "called ReaderGui.set_list_selected_item with args ('mark_samples', 'item')\n"
                "called ReaderGui.set_focus_to with args ('mark_samples',)\n")

    def test_check_selected(self, monkeypatch, capsys):
        """unittest for Reader.check_selected
        """
        def mock_get(self, *args):
            print('called ReaderGui.get_list_selection with args', args)
            return ['item']
        def mock_get_2(self, *args):
            print('called ReaderGui.get_list_selection with args', args)
            return ['item', 'list']
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.check_selected('listbox') == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_selection with args ('listbox',)\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'Please select one or more instruments')\n")
        assert testobj.check_selected('listbox', only_one=True) == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_selection with args ('listbox',)\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'Please select an instrument')\n")
        assert testobj.check_selected('listbox', only_one=True, for_now=True) == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_selection with args ('listbox',)\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'Please select one or more instruments')\n")
        testobj.gui.get_list_selection = mock_get
        assert testobj.check_selected('listbox') == ['item']
        assert capsys.readouterr().out == "called ReaderGui.get_list_selection with args ()\n"
        assert testobj.check_selected('listbox', only_one=True) == ['item']
        assert capsys.readouterr().out == "called ReaderGui.get_list_selection with args ()\n"
        assert testobj.check_selected('listbox', only_one=True, for_now=True) == ['item']
        assert capsys.readouterr().out == "called ReaderGui.get_list_selection with args ()\n"
        testobj.gui.get_list_selection = mock_get_2
        assert testobj.check_selected('listbox') == ['item', 'list']
        assert capsys.readouterr().out == "called ReaderGui.get_list_selection with args ()\n"
        assert testobj.check_selected('listbox', only_one=True) == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_selection with args ()\n"
                "called ReaderGui.show_message with args ('qqlq', 'One at a time, please')\n")
        assert testobj.check_selected('listbox', only_one=True, for_now=True) == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_selection with args ()\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'One at a time, please (for now)')\n")

    def test_move_to_right(self, monkeypatch, capsys):
        """unittest for Reader.move_to_right
        """
        def mock_check(*args):
            print('called Reader.check_selected with args', args)
            return []
        def mock_check_2(*args):
            print('called Reader.check_selected with args', args)
            return ['x', 'y']
        def mock_move(*args):
            print('called Reader.move_sideways with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.move_sideways = mock_move
        testobj.move_to_right()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('list_samples',)\n")
        testobj.check_selected = mock_check_2
        testobj.move_to_right()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('list_samples',)\n"
                "called Reader.move_sideways with args"
                " (['x', 'y'], 'list_samples', 'mark_samples')\n")

    def test_move_to_left(self, monkeypatch, capsys):
        """unittest for Reader.move_to_left
        """
        def mock_check(*args):
            print('called Reader.check_selected with args', args)
            return []
        def mock_check_2(*args):
            print('called Reader.check_selected with args', args)
            return ['x', 'y']
        def mock_move(*args):
            print('called Reader.move_sideways with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.move_sideways = mock_move
        testobj.move_to_left()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',)\n")
        testobj.check_selected = mock_check_2
        testobj.move_to_left()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',)\n"
                "called Reader.move_sideways with args"
                " (['x', 'y'], 'mark_samples', 'list_samples')\n")

    def test_move_sideways(self, monkeypatch, capsys):
        """unittest for Reader.move_sideways
        """
        monkeypatch.setattr(testee.shared, 'samp2other', {'xxx': 'z'})
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.usedtohave = {'xxx': 'q'}
        testobj.list_samples = 'samplelist'
        testobj.move_sideways(['xxx', 'xxx+yyy', 'zzz (r)'], 'samplelist', 'tolist')
        assert testobj.usedtohave == {'xxx': 'q'}
        assert capsys.readouterr().out == (
            "called ReaderGui.remove_from_list_by_item with args ('samplelist', 'zzz (r)')\n"
            "called ReaderGui.get_listitem_text with args ('samplelist', 'item-zzz (r)')\n"
            "called ReaderGui.set_listitem_text with args ('samplelist', 'item-zzz (r)',"
            " 'item-zzz (r) (i)')\n"
            "called ReaderGui.remove_from_list_by_item with args ('samplelist', 'xxx+yyy')\n"
            "called ReaderGui.get_listitem_text with args ('samplelist', 'item-xxx+yyy')\n"
            "called ReaderGui.set_listitem_text with args ('samplelist', 'item-xxx+yyy',"
            " 'item-xxx+yyy (iy)')\n"
            "called ReaderGui.remove_from_list_by_item with args ('samplelist', 'xxx')\n"
            "called ReaderGui.get_listitem_text with args ('samplelist', 'item-xxx')\n"
            "called ReaderGui.set_listitem_text with args ('samplelist', 'item-xxx',"
            " 'item-xxx (i)')\n"
            "called ReaderGui.clear_list_selection with args ('tolist',)\n"
            "called readerGui.insert_listitem with args ('tolist', 'item-xxx (i)')\n"
            "called ReaderGui.set_list_selected_item with args ('tolist', 'item-xxx (i)')\n"
            "called readerGui.insert_listitem with args ('tolist', 'item-xxx+yyy (iy)')\n"
            "called ReaderGui.set_list_selected_item with args ('tolist', 'item-xxx+yyy (iy)')\n"
            "called readerGui.insert_listitem with args ('tolist', 'item-zzz (r) (i)')\n"
            "called ReaderGui.set_list_selected_item with args ('tolist', 'item-zzz (r) (i)')\n"
            "called ReaderGui.set_focus_to with args ('tolist',)\n")
        testobj.usedtohave = {}
        testobj.move_sideways(['xxx (q)', 'xxx+yyy (z)'], 'fromlist', 'tolist')
        assert testobj.usedtohave == {'item-xxx': 'q', 'item-xxx+yyy': 'z'}
        assert capsys.readouterr().out == (
            "called ReaderGui.remove_from_list_by_item with args ('fromlist', 'xxx+yyy (z)')\n"
            "called ReaderGui.get_listitem_text with args ('fromlist', 'item-xxx+yyy (z)')\n"
            "called ReaderGui.set_listitem_text with args ('fromlist', 'item-xxx+yyy (z)',"
            " 'item-xxx+yyy')\n"
            "called ReaderGui.remove_from_list_by_item with args ('fromlist', 'xxx (q)')\n"
            "called ReaderGui.get_listitem_text with args ('fromlist', 'item-xxx (q)')\n"
            "called ReaderGui.set_listitem_text with args ('fromlist', 'item-xxx (q)',"
            " 'item-xxx')\n"
            "called ReaderGui.clear_list_selection with args ('tolist',)\n"
            "called readerGui.insert_listitem with args ('tolist', 'item-xxx')\n"
            "called ReaderGui.set_list_selected_item with args ('tolist', 'item-xxx')\n"
            "called readerGui.insert_listitem with args ('tolist', 'item-xxx+yyy')\n"
            "called ReaderGui.set_list_selected_item with args ('tolist', 'item-xxx+yyy')\n"
            "called ReaderGui.set_focus_to with args ('tolist',)\n")

    def test_move_drum_up(self, monkeypatch, capsys):
        """unittest for Reader.move_drum_up
        """
        def mock_check(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return []
        def mock_check_2(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return ['x', 'y']
        def mock_move(*args):
            print('called Reader.move_up with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.move_up = mock_move
        testobj.move_drum_up()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('mark_samples',) {'only_one': True, 'for_now': True}\n")
        testobj.check_selected = mock_check_2
        testobj.move_drum_up()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('mark_samples',) {'only_one': True, 'for_now': True}\n"
                "called Reader.move_up with args ('mark_samples', ['x', 'y'])\n")

    def test_move_drum_down(self, monkeypatch, capsys):
        """unittest for Reader.move_drum_down
        """
        def mock_check(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return []
        def mock_check_2(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return ['x', 'y']
        def mock_move(*args):
            print('called Reader.move_down with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.move_down = mock_move
        testobj.move_drum_down()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('mark_samples',) {'only_one': True, 'for_now': True}\n")
        testobj.check_selected = mock_check_2
        testobj.move_drum_down()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('mark_samples',) {'only_one': True, 'for_now': True}\n"
                "called Reader.move_down with args ('mark_samples', ['x', 'y'])\n")

    def test_move_inst_up(self, monkeypatch, capsys):
        """unittest for Reader.move_inst_up
        """
        def mock_check(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return []
        def mock_check_2(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return ['x', 'y']
        def mock_move(*args):
            print('called Reader.move_up with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.move_up = mock_move
        testobj.move_inst_up()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('list_samples',) {'only_one': True, 'for_now': True}\n")
        testobj.check_selected = mock_check_2
        testobj.move_inst_up()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('list_samples',) {'only_one': True, 'for_now': True}\n"
                "called Reader.move_up with args ('list_samples', ['x', 'y'])\n")

    def test_move_inst_down(self, monkeypatch, capsys):
        """unittest for Reader.move_inst_down
        """
        def mock_check(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return []
        def mock_check_2(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return ['x', 'y']
        def mock_move(*args):
            print('called Reader.move_down with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.move_down = mock_move
        testobj.move_inst_down()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('list_samples',) {'only_one': True, 'for_now': True}\n")
        testobj.check_selected = mock_check_2
        testobj.move_inst_down()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args"
                " ('list_samples',) {'only_one': True, 'for_now': True}\n"
                "called Reader.move_down with args ('list_samples', ['x', 'y'])\n")

    def test_move_up(self, monkeypatch, capsys):
        """unittest for Reader.move_up
        """
        def mock_get_index(*args):
            print('called ReaderGui.get_selected_rowindex with args', args)
            return 1
        selected = ['x', 'y']
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.move_up('listbox', selected)
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selected_rowindex with args ('listbox', 'x')\n")
        testobj.gui.get_selected_rowindex = mock_get_index
        testobj.move_up('listbox', selected)
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selected_rowindex with args ('listbox', 'x')\n"
                "called ReaderGui.remove_from_list_by_index with args ('listbox', 1)\n"
                "called readerGui.insert_listitem with args ('listbox', 'item-1', 0)\n"
                "called ReaderGui.select_item with args ('listbox', 'item-1')\n"
                "called ReaderGui.ensure_item_visible with args ('listbox', 1)\n")

    def test_move_down(self, monkeypatch, capsys):
        """unittest for Reader.move_down
        """
        def mock_get_count(*args):
            print('called ReaderGui.get_list_itemcount with args', args)
            return 2
        def mock_get_index(*args):
            print('called ReaderGui.get_selected_rowindex with args', args)
            return 1
        selected = ['x', 'y']
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.gui.get_list_itemcount = mock_get_count
        testobj.move_down('listbox', selected)
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selected_rowindex with args ('listbox', 'x')\n"
                "called ReaderGui.get_list_itemcount with args ('listbox',)\n"
                "called ReaderGui.remove_from_list_by_index with args ('listbox', 0)\n"
                "called readerGui.insert_listitem with args ('listbox', 'item-0', 1)\n"
                "called ReaderGui.select_item with args ('listbox', 'item-0')\n"
                "called ReaderGui.ensure_item_visible with args ('listbox', 0)\n")
        testobj.gui.get_selected_rowindex = mock_get_index
        testobj.move_down('listbox', selected)
        assert capsys.readouterr().out == (
                "called ReaderGui.get_selected_rowindex with args ('listbox', 'x')\n"
                "called ReaderGui.get_list_itemcount with args ('listbox',)\n")

    def test_assign(self, monkeypatch, capsys):
        """unittest for Reader.assign
        """
        def mock_check(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return []
        def mock_check_2(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return ['x', 'y']
        def mock_get(*args):
            print('called ReaderGui.get_listitem_text with args', args)
            return 'inst >data<'
        def mock_get_text(*args, **kwargs):
            print('called ReaderGui.get_text_from_user with args', args, kwargs)
            return 'text'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.assign()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {'only_one': True}\n")
        testobj.check_selected = mock_check_2
        testobj.assign()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {'only_one': True}\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'x')\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'x')\n"
                "called ReaderGui.get_text_from_user with args"
                " ('qqlq', 'Enter letter(s) to be printed for \"x\"\\n"
                "(\"*\" for a midi drumtrack)') {'text': ''}\n")
        testobj.gui.get_listitem_text = mock_get
        testobj.assign()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {'only_one': True}\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'x')\n"
                "called ReaderGui.get_text_from_user with args"
                " ('qqlq', 'Enter letter(s) to be printed for \"inst\"\\n"
                "(\"*\" for a midi drumtrack)') {'text': 'data'}\n")
        testobj.gui.get_text_from_user = mock_get_text
        testobj.assign()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {'only_one': True}\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'x')\n"
                "called ReaderGui.get_text_from_user with args"
                " ('qqlq', 'Enter letter(s) to be printed for \"inst\"\\n"
                "(\"*\" for a midi drumtrack)') {'text': 'data'}\n"
                "called ReaderGui.set_listitem_text with args ('mark_samples', 'x',"
                " 'inst (text)')\n")

    def test_remove(self, monkeypatch, capsys):
        """unittest for Reader.remove
        """
        def mock_check(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return []
        def mock_check_2(*args, **kwargs):
            print('called Reader.check_selected with args', args, kwargs)
            return ['x', 'y']
        def mock_get(*args):
            print('called ReaderGui.get_listitem_text with args', args)
            return f'dummy_sample ({args[0]})'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_selected = mock_check
        testobj.remove()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {}\n")
        testobj.check_selected = mock_check_2
        testobj.remove()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {}\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'x')\n"
                "called ReaderGui.show_message with args"
                " ('qqlq', 'You can only remove dummy samples')\n")
        testobj.gui.get_listitem_text = mock_get
        testobj.remove()
        assert capsys.readouterr().out == (
                "called Reader.check_selected with args ('mark_samples',) {}\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'x')\n"
                "called ReaderGui.get_listitem_text with args ('mark_samples', 'y')\n"
                "called ReaderGui.remove_from_list_by_item with args ('mark_samples', 'x')\n"
                "called ReaderGui.remove_from_list_by_item with args ('mark_samples', 'y')\n")

    def test_change_dest(self, monkeypatch, capsys):
        """unittest for Reader.change_dest
        """
        def mock_get(*args):
            print('called ReaderGui.get_directory with args', args)
            return 'yyy'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.newdir = 'xxx'
        testobj.change_dest()
        assert testobj.newdir == 'xxx'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_directory with args ('Select Directory', 'xxx')\n")
        testobj.gui.get_directory = mock_get
        testobj.change_dest()
        assert testobj.newdir == 'yyy'
        assert capsys.readouterr().out == (
                "called ReaderGui.get_directory with args ('Select Directory', 'xxx')\n"
                "called ReaderGui.set_textfield_value with args ('destfield', 'yyy')\n")

    def test_options(self, monkeypatch, capsys):
        """unittest for Reader.options
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_full = 'check_full'
        testobj.options()
        assert capsys.readouterr().out == (
                "called ReaderGui.set_focus_to with args ('check_full',)\n")

    def test_show_output(self, monkeypatch, capsys):
        """unittest for Raeder.show_output
        """
        def mock_check():
            print('called Reader.check_letter_assignments')
            return 'message'
        def mock_check_2():
            print('called Reader.check_letter_assignments')
            return ''
        def mock_do(*args, **kwargs):
            print('called Reader.do_creation wth args', args, kwargs)
            return [('title', 'pagedata'), ('x', 'y')], ''
        def mock_do_2(*args, **kwargs):
            print('called Reader.do_creation with args', args, kwargs)
            return '', ['err', 'ors']
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_letter_assignments = mock_check
        testobj.do_creation = mock_do
        testobj.loaded = None
        testobj.show_output()
        assert capsys.readouterr().out == (
                "called ReaderGui.show_message with args ('qqlq', 'Please load a module first')\n")
        testobj.loaded = "x"
        testobj.show_output()
        assert capsys.readouterr().out == (
                "called Reader.check_letter_assignments\n"
                "called ReaderGui.show_message with args ('qqlq', 'message')\n")
        testobj.check_letter_assignments = mock_check_2
        testobj.show_output()
        assert capsys.readouterr().out == (
                "called Reader.check_letter_assignments\n"
                "called Reader.do_creation wth args () {'to_screen': True}\n"
                "called ReaderGui.start_output_dialog\n"
                "called ReaderGui.add_page_to_dialog with args ('dialog', 'title')\n"
                "called ReaderGui.add_text_to_page with args ('page', 'pagedata')\n"
                "called ReaderGui.add_page_to_dialog with args ('dialog', 'x')\n"
                "called ReaderGui.add_text_to_page with args ('page', 'y')\n"
                "called ReaderGui.send_dialog with args ('dialog',)\n")
        testobj.do_creation = mock_do_2
        testobj.show_output()
        assert capsys.readouterr().out == (
                "called Reader.check_letter_assignments\n"
                "called Reader.do_creation with args () {'to_screen': True}\n"
                "called ReaderGui.show_message with args ('qqlq', 'err\\nors')\n")

    def test_create_files(self, monkeypatch, capsys, tmp_path):
        """unittest for Reader.create_files
        """
        def mock_mkdir(*args, **kwargs):
            print('called path.mkdir with args', args, kwargs)
        def mock_check():
            print('called Reader.check_letter_assignments')
            return 'message'
        def mock_check_2():
            print('called Reader.check_letter_assignments')
            return ''
        def mock_do():
            print('called Reader.do_creation')
            return 'data', ''
        def mock_do_2():
            print('called Reader.do_creation')
            return '', ['err', 'ors']
        monkeypatch.setattr(testee.pathlib.Path, 'mkdir', mock_mkdir)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.newdir = tmp_path / 'xxx' / 'yyy'
        testobj.check_letter_assignments = mock_check
        testobj.do_creation = mock_do
        testobj.loaded = None
        testobj.create_files()
        assert capsys.readouterr().out == (
                "called ReaderGui.show_message with args ('qqlq', 'Please load a module first')\n")
        testobj.loaded = "x"
        testobj.create_files()
        assert capsys.readouterr().out == (
                "called Reader.check_letter_assignments\n"
                "called ReaderGui.show_message with args ('qqlq', 'message')\n")
        testobj.check_letter_assignments = mock_check_2
        testobj.create_files()
        assert capsys.readouterr().out == (
                "called Reader.check_letter_assignments\n"
                "called path.mkdir with args"
                f" ({testobj.newdir!r},) {{'exist_ok': True, 'parents': True}}\n"
                "called Reader.do_creation\n"
                "called ReaderGui.show_message with args ('qqlq', 'Done')\n")
        testobj.do_creation = mock_do_2
        testobj.create_files()
        assert capsys.readouterr().out == (
                "called Reader.check_letter_assignments\n"
                "called path.mkdir with args"
                f" ({testobj.newdir!r},) {{'exist_ok': True, 'parents': True}}\n"
                "called Reader.do_creation\n"
                "called ReaderGui.show_message with args ('qqlq', 'err\\nors')\n")

    def test_help(self, monkeypatch, capsys):
        """unittest for Reader.help
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.helpitems = ['xxx', 'yyy']
        testobj.help()
        assert capsys.readouterr().out == (
                "called ReaderGui.show_message with args ('Keyboard Shortcuts', 'xxx\\nyyy')\n")

    def test_exit(self, monkeypatch, capsys):
        """unittest for Reader.exit
        """
        def mock_write(self, data):
            print(f"called path.write_text with args {self} '{data}'")
        monkeypatch.setattr(testee.pathlib.Path, 'write_text', mock_write)
        monkeypatch.setattr(testee, 'mru_filename', testee.pathlib.Path('fff'))
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._mru_items = ['xxx', 'yyy']
        testobj.exit()
        assert capsys.readouterr().out == ("called path.write_text with args fff 'xxx\nyyy\n'\ncalled ReaderGui.close\n")

    def test_check_letter_assignments(self, monkeypatch, capsys):
        """unittest for Reader.check_letter_assignments
        """
        def mock_get(*args):
            print('called ReaderGui.get_list_itemtexts with args', args)
            return ['item (x)', 'texts']
        def mock_get_2(*args):
            print('called ReaderGui.get_list_itemtexts with args', args)
            return ['item (x)', 'texts (x)']
        def mock_get_3(*args):
            print('called ReaderGui.get_list_itemtexts with args', args)
            # return ['item (*)', 'texts (x)']
            return ['item (xy)', 'texts (x)', 'next (xz)']
        def mock_get_4(*args):
            print('called ReaderGui.get_list_itemtexts with args', args)
            return ['item (i)', 'texts (x)']
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.remove_button = 'remove_button'
        assert testobj.check_letter_assignments() == ""
        assert testobj.assigned == ([], [], '')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_itemtexts with args ('mark_samples',)\n")
        monkeypatch.setattr(testobj.gui, 'get_list_itemtexts', mock_get)
        assert testobj.check_letter_assignments() == "Please assign letters to *all* drumtracks"
        assert testobj.assigned == (['item'], ['x'], '')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_itemtexts with args ('mark_samples',)\n")
        monkeypatch.setattr(testobj.gui, 'get_list_itemtexts', mock_get_2)
        assert testobj.check_letter_assignments() == (
                "Please correct multiple assignments to the same letter")
        assert testobj.assigned == (['item', 'texts'], ['x', 'x'], 'xx')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_itemtexts with args ('mark_samples',)\n")
        monkeypatch.setattr(testobj.gui, 'get_list_itemtexts', mock_get_3)
        # breakpoint()
        assert testobj.check_letter_assignments() == (
                "Do not forget to also reorder the dummy sample(s)"
                " so their letters are in the right position")
        assert testobj.assigned == (['item', 'texts', 'next'], ['xy', 'x', 'xz'], 'x')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_itemtexts with args ('mark_samples',)\n"
                "called ReaderGui.create_dummy_sampleitem with args"
                " ('mark_samples', 'dummy_sample (y)')\n"
                "called ReaderGui.unselect_selected_listitems with args ('mark_samples',)\n"
                "called ReaderGui.select_item with args ('mark_samples', None)\n"
                "called ReaderGui.enable_field with args ('remove_button', True)\n"
                "called ReaderGui.create_dummy_sampleitem with args"
                " ('mark_samples', 'dummy_sample (z)')\n"
                "called ReaderGui.select_item with args ('mark_samples', None)\n"
                "called ReaderGui.enable_field with args ('remove_button', True)\n")
        monkeypatch.setattr(testobj.gui, 'get_list_itemtexts', mock_get_4)
        assert testobj.check_letter_assignments() == ""
        assert testobj.assigned == (['item', 'texts'], ['i', 'x'], 'ix')
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_itemtexts with args ('mark_samples',)\n")

    def test_get_general_filename(self, monkeypatch, capsys):
        """unittest for Reader.get_general_filename
        """
        def mock_get(*args):
            print('called Reader.get_instrument_filename with args', args)
            return f'inst_{args[0]}'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.get_instrument_filename = mock_get
        assert testobj.get_general_filename() == "inst_general"
        assert capsys.readouterr().out == (
                "called Reader.get_instrument_filename with args ('general',)\n")

    def test_get_drums_filename(self, monkeypatch, capsys):
        """unittest for Reader.get_drums_filename
        """
        def mock_get(*args):
            print('called Reader.get_instrument_filename with args', args)
            return f'inst_{args[0]}'
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.get_instrument_filename = mock_get
        assert testobj.get_drums_filename() == "inst_drums"
        assert capsys.readouterr().out == (
                "called Reader.get_instrument_filename with args ('drums',)\n")

    def test_get_instrument_filename(self, monkeypatch, capsys):
        """unittest for Reader.get_instrument_filename
        """
        def mock_get(*args):
            print('called MockReaderGui.get_textfield_value with args', args)
            return args[0]
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.gui.get_textfield_value = mock_get
        # testobj.newdir = 'newdir'
        testobj.dest = 'newdir'
        testobj.dts = 'timestamp'
        testobj.ftype = 'mod'
        assert testobj.get_instrument_filename('instname') == "newdir/timestamp-mod-instname"

    def test_list_items(self, monkeypatch, capsys):
        """unittest for Reader.list_items
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.list_items('listbox') == []
        assert capsys.readouterr().out == (
                "called ReaderGui.get_list_itemtexts with args ('listbox',)\n")

    def test_do_creation(self, monkeypatch, capsys):
        """unittest for Reader.do_creation
        """
        def mock_process(*args):
            print('called ReaderModule.process with args', args)
            return []
        def mock_process_2(*args):
            print('called ReaderModule.process with args', args)
            return ['x', 'y']
        monkeypatch.setattr(testee.datetime, 'datetime', MockDatetime)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.check_align = 'check_align'
        testobj.check_full = 'check_full'
        testobj.max_events = 'max_events'
        testobj.check_nonempty = 'check_nonempty'
        testobj.check_allinone = 'check_allinone'
        testobj.loaded = types.SimpleNamespace(process=mock_process)
        assert testobj.do_creation() == []
        assert testobj.dts == '20000101000000'
        assert capsys.readouterr().out == (
                "called Gui.set_waiting_cursor\n"
                "called ReaderGui.get_checkbox_value with args ('check_align',)\n"
                "called ReaderGui.get_checkbox_value with args ('check_full',)\n"
                "called ReaderGui.get_spinbox_value with args ('max_events',)\n"
                "called ReaderGui.get_checkbox_value with args ('check_nonempty',)\n"
                "called ReaderGui.get_checkbox_value with args ('check_allinone',)\n"
                f"called ReaderModule.process with args ({testobj},"
                " {'short_format': True, 'continuous': False, 'max_events': 0,"
                " 'crop_empty': False, 'single_file': False, 'to_screen': False})\n"
                "called Gui.unset_waiting_cursor\n")
        testobj.loaded.process = mock_process_2
        assert testobj.do_creation(to_screen=True) == ['x', 'y']
        assert testobj.dts == '20000101000000'
        assert capsys.readouterr().out == (
                "called Gui.set_waiting_cursor\n"
                "called ReaderGui.get_checkbox_value with args ('check_align',)\n"
                "called ReaderGui.get_checkbox_value with args ('check_full',)\n"
                "called ReaderGui.get_spinbox_value with args ('max_events',)\n"
                "called ReaderGui.get_checkbox_value with args ('check_nonempty',)\n"
                "called ReaderGui.get_checkbox_value with args ('check_allinone',)\n"
                f"called ReaderModule.process with args ({testobj},"
                " {'short_format': True, 'continuous': False, 'max_events': 0,"
                " 'crop_empty': False, 'single_file': False, 'to_screen': True})\n"
                "called Gui.unset_waiting_cursor\n")

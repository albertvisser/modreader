"""unittests for ./readerapp/tkgui.py
"""
import types
# import pytest
from readerapp import tkgui as testee
from mockgui import mockttkwidgets as mocktk


class TestReaderGui:
    """unittests for tkgui.ReaderGui
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for tkgui.ReaderGui object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called ReaderGui.__init__ with args', args)
        monkeypatch.setattr(testee.ReaderGui, '__init__', mock_init)
        testobj = testee.ReaderGui()
        assert capsys.readouterr().out == 'called ReaderGui.__init__ with args ()\n'
        testobj.textvars = {}
        return testobj

    def test_init(self, monkeypatch, capsys):
        """unittest for ReaderGui.__init__
        """
        orig_init = testee.tk.Tk.__init__
        def mock_init(self, *args, **kwargs):
            print('called Tk.__init__')
            orig_init(self, *args, **kwargs)
        def mock_title(self, title):
            print(f"called Tk.title with arg '{title}'")
        # monkeypatch.setattr(testee.Frame, '__init__', mocktk.MockFrame.__init__)
        # monkeypatch.setattr(testee.tk.Frame, 'pack', mocktk.MockFrame.pack)
        monkeypatch.setattr(testee.ReaderGui, 'pack', mocktk.MockFrame.pack)
        monkeypatch.setattr(testee.tk.Tk, '__init__', mock_init)
        monkeypatch.setattr(testee.tk.Tk, 'title', mock_title)
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        testobj = testee.ReaderGui('app', 'title')
        assert testobj.app == 'app'
        assert testobj.textvars == {}
        assert capsys.readouterr().out == ("called Tk.__init__\n"
                                           "called Tk.title with arg 'title'\n"
                                           "called Frame.__init__ with args Tk () {}\n"
                                           "called Frame.pack with args"
                                           " () {'fill': 'both', 'expand': True, 'side': 'top'}\n")

    def test_start_screen_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.start_screen_line
        """
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.start_screen_line(margin=0)
        assert isinstance(result, testee.ttk.Frame)
        assert capsys.readouterr().out == (
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Label.__init__ with args MockFrame () {'text': ''}\n"
                "called Label.pack with args () {'side': 'left'}\n")
        result = testobj.start_screen_line(margin=0, first=True)
        assert isinstance(result, testee.ttk.Frame)
        assert capsys.readouterr().out == (
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Frame.pack with args () {'side': 'top', 'pady': 5}\n"
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Label.__init__ with args MockFrame () {'text': ''}\n"
                "called Label.pack with args () {'side': 'left'}\n")

    def test_end_screen_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.end_screen_line
        """
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        testobj.end_screen_line(frm, margin=0)
        assert capsys.readouterr().out == (
                "called Label.__init__ with args MockFrame () {'text': ''}\n"
                "called Label.pack with args () {'side': 'right'}\n"
                "called Frame.pack with args () {'side': 'top'}\n")
        testobj.end_screen_line(frm, margin=0, last=True)
        assert capsys.readouterr().out == (
                "called Label.__init__ with args MockFrame () {'text': ''}\n"
                "called Label.pack with args () {'side': 'right'}\n"
                "called Frame.pack with args () {'side': 'top'}\n"
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Frame.pack with args () {'side': 'bottom', 'pady': 5}\n")

    def test_add_selector_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_selector_to_line
        """
        monkeypatch.setattr(testee.tk, 'StringVar', mocktk.MockStringVar)
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        monkeypatch.setattr(testee.ttk, 'Combobox', mocktk.MockComboBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_selector_to_line(frm, 'caption', ['items'], 'callback')
        assert isinstance(result, testee.ttk.Combobox)
        var = testobj.textvars[result]
        assert isinstance(var, testee.tk.StringVar)
        assert capsys.readouterr().out == (
                "called Label.__init__ with args MockFrame () {'text': 'caption', 'width': 17}\n"
                "called Label.pack with args () {'side': 'left'}\n"
                "called StringVar.__init__ with args ()\n"
                "called ComboBox.__init__ with args MockFrame"
                f" () {{'width': 60, 'values': ['items'], 'textvariable': {var!r}}}\n"
                "called Combobox.set with args ('items',)\n"
                "called ComboBox.pack with args () {'side': 'left', 'padx': 5, 'pady': 5}\n")

    def test_add_button_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_button_to_line
        """
        def mock_info(*args):
            print('called get_shortcut_info with args', args)
            return 0, args[0], args[0][0]
        def mock_bind(*args):
            print('called Tk.bind_all with args', args)
        monkeypatch.setattr(testee.ttk, 'Button', mocktk.MockButton)
        monkeypatch.setattr(testee, 'get_shortcut_info', mock_info)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(bind_all=mock_bind)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        testobj.add_button_to_line(frm, 'caption', 'callback')
        assert capsys.readouterr().out == (
                "called get_shortcut_info with args ('caption',)\n"
                "called Button.__init__ with args MockFrame ()"
                " {'text': 'caption', 'command': 'callback', 'underline': 0}\n"
                "called Button.pack with args () {'side': 'left', 'padx': 5}\n"
                "called Button.bind with args ('<Return>', 'callback')\n"
                "called Tk.bind_all with args ('<Alt-c>', 'callback')\n")

    def test_add_text_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_text_to_line
        """
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        testobj.add_text_to_line(frm, 'caption')
        assert capsys.readouterr().out == (
                "called Label.__init__ with args MockFrame () {'text': 'caption'}\n"
                "called Label.pack with args () {'side': 'left'}\n")

    def test_add_textfield_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_textfield_to_line
        """
        monkeypatch.setattr(testee.tk, 'StringVar', mocktk.MockStringVar)
        monkeypatch.setattr(testee.ttk, 'Entry', mocktk.MockEntry)
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_textfield_to_line(frm, 'value')
        assert isinstance(result, testee.ttk.Entry)
        var = testobj.textvars[result]
        assert isinstance(var, testee.tk.StringVar)
        assert capsys.readouterr().out == (
                "called StringVar.__init__ with args ()\n"
                "called StringVar.set with arg 'value'\n"
                "called Entry.__init__ with args MockFrame"
                f" () {{'width': 40, 'textvariable': {var!r}}}\n"
                "called Entry.pack with args () {'side': 'left'}\n")

    def test_start_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.start_column
        """
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.start_column(frm, margin=0)
        assert isinstance(result, testee.ttk.Frame)
        assert capsys.readouterr().out == "called Frame.__init__ with args MockFrame () {}\n"

    def test_end_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.end_column
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        col = mocktk.MockFrame()
        assert capsys.readouterr().out == ("called Frame.__init__ with args () {}\n"
                                           "called Frame.__init__ with args () {}\n")
        testobj.end_column(col, frm, margin=0)
        assert capsys.readouterr().out == (
                "called Frame.pack with args () {'expand': True, 'side': 'left', 'padx': 10}\n")

    def test_add_text_to_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_text_to_column
        """
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        testobj = self.setup_testobj(monkeypatch, capsys)
        col = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        testobj.add_text_to_column(col, 'caption')
        assert capsys.readouterr().out == (
                "called Label.__init__ with args MockFrame () {'text': 'caption'}\n"
                "called Label.pack with args () {'side': 'top'}\n")

    def test_add_buttons_to_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_buttons_to_column
        """
        def mock_info(*args):
            print('called get_shortcut_info with args', args)
            if args[0] == 'text1':
                return 0, args[0], args[0][0]
            return 1, args[0], ''
        def mock_bind(*args):
            print('called Tk.bind_all with args', args)
        monkeypatch.setattr(testee.ttk, 'Button', mocktk.MockButton)
        monkeypatch.setattr(testee, 'get_shortcut_info', mock_info)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(bind_all=mock_bind)
        col = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_buttons_to_column(col, [('text1', 'callback1'),
                                                     ('text2', 'callback2')])
        assert isinstance(result[0], testee.ttk.Button)
        assert isinstance(result[1], testee.ttk.Button)
        assert capsys.readouterr().out == (
                "called get_shortcut_info with args ('text1',)\n"
                "called Button.__init__ with args MockFrame"
                " () {'text': 'text1', 'command': 'callback1'}\n"
                "called Button.pack with args () {}\n"
                "called Button.bind with args ('<Return>', 'callback1')\n"
                "called Tk.bind_all with args ('<Alt-t>', 'callback1')\n"
                "called get_shortcut_info with args ('text2',)\n"
                "called Button.__init__ with args MockFrame"
                " () {'text': 'text2', 'command': 'callback2', 'underline': 1}\n"
                "called Button.pack with args () {}\n"
                "called Button.bind with args ('<Return>', 'callback2')\n")

    def test_add_list_to_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_list_to_column
        """
        monkeypatch.setattr(testee.tk, 'Listbox', mocktk.MockList)
        testobj = self.setup_testobj(monkeypatch, capsys)
        col = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_list_to_column(col)
        assert isinstance(result, testee.tk.Listbox)
        assert capsys.readouterr().out == (
                "called List.__init__ with args MockFrame"
                " () {'width': 32, 'selectmode': 'extended', 'exportselection': False}\n"
                "called List.pack with args () {'side': 'left'}\n")

    def test_add_grid_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_grid_to_line
        """
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        testobj = self.setup_testobj(monkeypatch, capsys)
        frm = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_grid_to_line(frm)
        assert isinstance(result, testee.ttk.Frame)
        assert capsys.readouterr().out == (
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Frame.pack with args () {'side': 'left', 'fill': 'both'}\n")

    def test_add_checkbox_to_grid(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_checkbox_to_grid
        """
        monkeypatch.setattr(testee.tk, 'IntVar', mocktk.MockIntVar)
        monkeypatch.setattr(testee.ttk, 'Checkbutton', mocktk.MockCheckBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        gbox = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_checkbox_to_grid(gbox, 'row', 'col', 'caption')
        assert isinstance(result, testee.ttk.Checkbutton)
        var = testobj.textvars[result]
        assert isinstance(var, testee.tk.IntVar)
        assert capsys.readouterr().out == (
                "called IntVar.__init__ with args ()\n"
                "called IntVar.set with arg '0'\n"
                "called CheckBox.__init__ with args MockFrame ()"
                f" {{'text': 'caption', 'variable': {var}}}\n"
                "called CheckBox.grid with args"
                " () {'row': 'row', 'column': 'col', 'sticky': 'w', 'padx': 10}\n")

    def test_add_spinbox_to_grid(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_spinbox_to_grid
        """
        monkeypatch.setattr(testee.tk, 'IntVar', mocktk.MockIntVar)
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        monkeypatch.setattr(testee.tk, 'Spinbox', mocktk.MockSpinBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        gbox = mocktk.MockFrame()
        assert capsys.readouterr().out == "called Frame.__init__ with args () {}\n"
        result = testobj.add_spinbox_to_grid(gbox, 'row', 'col', 'start', 'step', 'text_before',
                                             'text_after')
        assert isinstance(result, testee.tk.Spinbox)
        var = testobj.textvars[result]
        assert isinstance(var, testee.tk.IntVar)
        assert capsys.readouterr().out == (
                "called IntVar.__init__ with args ()\n"
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Label.__init__ with args MockFrame () {'text': 'text_before'}\n"
                "called Label.pack with args () {'side': 'left'}\n"
                "called SpinBox.__init__ with args MockFrame"
                " () {'width': 2, 'from_': 'start', 'to': 'startstepstepstepstepstep',"
                f" 'increment': 'step', 'textvariable': {var}}}\n"
                "called SpinBox.pack with args () {'side': 'left'}\n"
                "called Label.__init__ with args MockFrame () {'text': 'text_after'}\n"
                "called Label.pack with args () {'side': 'left'}\n"
                "called Frame.grid with args"
                " () {'row': 'row', 'column': 'col', 'sticky': 'w', 'padx': 10}\n")

    def test_finalize_screen(self, monkeypatch, capsys):
        """unittest for ReaderGui.finalize_screen
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        focusfield = mocktk.MockWidget()
        assert capsys.readouterr().out == "called Widget.__init__ with args () {}\n"
        testobj.finalize_screen(focusfield)
        assert capsys.readouterr().out == "called Widget.focus_set\n"

    def test_create_action(self, monkeypatch, capsys):
        """unittest for ReaderGui.create_action
        """
        def mock_bind(*args):
            print('called Tk.bind_all with args', args)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(bind_all=mock_bind)
        testobj.create_action('name', 'shortcut', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<shortcut>', 'callback')\n")
        testobj.create_action('name', 'Ctrl+A', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<Control-a>', 'callback')\n")
        testobj.create_action('name', 'Shift+Alt+Del', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<Shift-Alt-Delete>', 'callback')\n")
        testobj.create_action('name', 'xxx+Right', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<xxx-Right>', 'callback')\n"
                "called Tk.bind_all with args ('<xxx-KP_Right>', 'callback')\n")
        testobj.create_action('name', 'xxx+Left', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<xxx-Left>', 'callback')\n"
                "called Tk.bind_all with args ('<xxx-KP_Left>', 'callback')\n")
        testobj.create_action('name', 'xxx+Up', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<xxx-Up>', 'callback')\n"
                "called Tk.bind_all with args ('<xxx-KP_Up>', 'callback')\n")
        testobj.create_action('name', 'xxx+Down', 'callback')
        assert capsys.readouterr().out == (
                "called Tk.bind_all with args ('<xxx-Down>', 'callback')\n"
                "called Tk.bind_all with args ('<xxx-KP_Down>', 'callback')\n")

    def test_go(self, monkeypatch, capsys):
        """unittest for ReaderGui.go
        """
        def mock_mainloop(*args):
            print('called Tk.mainloop')
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(mainloop=mock_mainloop)
        testobj.go()
        assert capsys.readouterr().out == "called Tk.mainloop\n"

    def test_set_waiting_cursor(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_waiting_cursor
        """
        def mock_configure(**kwargs):
            print('called Tk.configure with args', kwargs)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(configure=mock_configure)
        testobj.set_waiting_cursor()
        assert capsys.readouterr().out == "called Tk.configure with args {'cursor': 'watch'}\n"

    def test_unset_waiting_cursor(self, monkeypatch, capsys):
        """unittest for ReaderGui.unset_waiting_cursor
        """
        def mock_configure(**kwargs):
            print('called Tk.configure with args', kwargs)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(configure=mock_configure)
        testobj.unset_waiting_cursor()
        assert capsys.readouterr().out == "called Tk.configure with args {'cursor': 'arrow'}\n"

    def test_set_focus_to(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_focus_to
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        widget = mocktk.MockWidget()
        assert capsys.readouterr().out == "called Widget.__init__ with args () {}\n"
        testobj.set_focus_to(widget)
        assert capsys.readouterr().out == "called Widget.focus_set\n"

    def test_get_selector_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_selector_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cb = mocktk.MockComboBox()
        testobj.textvars[cb] = mocktk.MockStringVar()
        assert capsys.readouterr().out == ("called ComboBox.__init__ with args () {}\n"
                                           "called StringVar.__init__ with args ()\n")
        assert testobj.get_selector_text(cb) == ""
        assert capsys.readouterr().out == "called StringVar.get\n"

    def test_set_selector_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_selector_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cb = mocktk.MockComboBox()
        testobj.textvars[cb] = mocktk.MockStringVar()
        assert capsys.readouterr().out == ("called ComboBox.__init__ with args () {}\n"
                                           "called StringVar.__init__ with args ()\n")
        testobj.set_selector_text(cb, 'text')
        assert capsys.readouterr().out == "called StringVar.set with arg 'text'\n"

    def test_add_item_to_selector(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_item_to_selector
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cb = mocktk.MockComboBox()
        assert capsys.readouterr().out == "called ComboBox.__init__ with args () {}\n"
        testobj.add_item_to_selector(cb, 'item')
        assert capsys.readouterr().out == "called Combobox.insert with args ('item', 0)\n"

    def test_get_filename_to_open(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_filename_to_open
        """
        monkeypatch.setattr(testee.tkFileDialog, 'askopenfilename', mocktk.mock_askopen_nofile)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_filename_to_open('caption', 'default', 'filtertext') == ""
        assert capsys.readouterr().out == ("called FileDialog.askopenfilename with args"
                                           " {'initialdir': '', 'initialfile': 'default'}\n")
        monkeypatch.setattr(testee.tkFileDialog, 'askopenfilename', mocktk.mock_askopen_file)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_filename_to_open('caption', 'default', 'filtertext') == "filename"
        assert capsys.readouterr().out == ("called FileDialog.askopenfilename with args"
                                           " {'initialdir': '', 'initialfile': 'default'}\n")

    def test_get_directory(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_directory
        """
        monkeypatch.setattr(testee.tkFileDialog, 'askdirectory', mocktk.mock_askopen_nofile)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_directory('xxx', 'yyy') == ''
        assert capsys.readouterr().out == (
                "called FileDialog.askopenfilename with args"
                " {'title': 'xxx', 'initialdir': 'yyy', 'mustexist': True}\n")
        monkeypatch.setattr(testee.tkFileDialog, 'askdirectory', mocktk.mock_askopen_file)
        assert testobj.get_directory('xxx', 'yyy') == 'filename'
        assert capsys.readouterr().out == (
                "called FileDialog.askopenfilename with args"
                " {'title': 'xxx', 'initialdir': 'yyy', 'mustexist': True}\n")

    def test_show_message(self, monkeypatch, capsys):
        """unittest for ReaderGui.show_message
        """
        monkeypatch.setattr(testee.tkMessageBox, 'showinfo', mocktk.mock_show_info)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.show_message('caption', 'message')
        assert capsys.readouterr().out == (
                "called MessageBox.showinfo with args ('caption', 'message') {}\n")

    def test_set_textfield_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_textfield_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        textfield = mocktk.MockEntry()
        testobj.textvars[textfield] = mocktk.MockStringVar()
        assert capsys.readouterr().out == ("called Entry.__init__ with args () {}\n"
                                           "called StringVar.__init__ with args ()\n")
        testobj.set_textfield_value(textfield, 'text')
        assert capsys.readouterr().out == "called StringVar.set with arg 'text'\n"

    def test_get_textfield_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_textfield_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        textfield = mocktk.MockEntry()
        testobj.textvars[textfield] = mocktk.MockStringVar()
        assert capsys.readouterr().out == ("called Entry.__init__ with args () {}\n"
                                           "called StringVar.__init__ with args ()\n")
        assert testobj.get_textfield_value(textfield) == ''
        assert capsys.readouterr().out == "called StringVar.get\n"

    def test_clear_listbox(self, monkeypatch, capsys):
        """unittest for ReaderGui.clear_listbox
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.clear_listbox(lb)
        assert capsys.readouterr().out == "called List.delete with args (0, 'end')\n"

    def test_populate_listbox(self, monkeypatch, capsys):
        """unittest for ReaderGui.populate_listbox
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.populate_listbox(lb, ['val', 'ues'])
        assert capsys.readouterr().out == ("called List.insert with args ('end', 'val')\n"
                                           "called List.insert with args ('end', 'ues')\n")

    def test_get_list_itemcount(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_itemcount
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.get_list_itemcount(lb) == 0
        assert capsys.readouterr().out == "called List.size\n"

    def test_get_list_selected_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_selected_item
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.get_list_selected_item(lb) == ""
        assert capsys.readouterr().out == ("called List.get with args ('active',)\n")

    def test_set_list_selected_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_list_selected_item
        """
        def mock_size():
            print('called List.size')
            return 2
        def mock_get(*args):
            print('called List.get with args', args)
            return ['xxx', 'yyy'][args[0]]
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.set_list_selected_item(lb, 'item')
        assert capsys.readouterr().out == ("called List.size\n")
        lb.size = mock_size
        testobj.set_list_selected_item(lb, 'item')
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.get with args (1,)\n")
        lb.get = mock_get
        testobj.set_list_selected_item(lb, 'xxx')
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.selection_set with args (0,)\n")

    def test_get_list_selection(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_selection
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.get_list_selection(lb) == ()
        assert capsys.readouterr().out == "called List.curselection\n"

    def test_get_selected_rowindex(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_selected_rowindex
        """
        def mock_size():
            print('called List.size')
            return 2
        def mock_get(*args):
            print('called List.get with args', args)
            return ['xxx', 'yyy'][args[0]]
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.get_selected_rowindex(lb, 1) == 1
        assert capsys.readouterr().out == ""
        lb.size = mock_size
        assert testobj.get_selected_rowindex(lb, 'item') == 1  # bij item niet gevonden krijg je de laatste
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.get with args (1,)\n")
        lb.get = mock_get
        assert testobj.get_selected_rowindex(lb, 'xxx') == 0
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n")

    def test_remove_from_list_by_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.remove_from_list_by_item
        """
        def mock_get(*args):
            print('called List.get with args', args)
            return 'item'
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        lb.get = mock_get
        assert testobj.remove_from_list_by_item(lb, 'item') == "item"
        assert capsys.readouterr().out == ("called List.get with args ('item',)\n"
                                           "called List.delete with args ('item',)\n")

    def test_remove_from_list_by_index(self, monkeypatch, capsys):
        """unittest for ReaderGui.remove_from_list_by_index
        """
        def mock_get(*args):
            print('called List.get with args', args)
            return 'item'
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        lb.get = mock_get
        assert testobj.remove_from_list_by_index(lb, 'index') == "item"
        assert capsys.readouterr().out == ("called List.get with args ('index',)\n"
                                           "called List.delete with args ('index',)\n")

    def test_insert_listitem(self, monkeypatch, capsys):
        """unittest for ReaderGui.insert_listitem
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.insert_listitem(lb, 'item', 'index')
        assert capsys.readouterr().out == "called List.insert with args ('index', 'item')\n"

    def test_select_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.select_item
        """
        def mock_size():
            print('called List.size')
            return 2
        def mock_get(*args):
            print('called List.get with args', args)
            return ['xxx', 'yyy'][args[0]]
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.select_item(lb, 'item')
        assert capsys.readouterr().out == "called List.size\n"
        lb.size = mock_size
        testobj.select_item(lb, 'item')
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.get with args (1,)\n")
        lb.get = mock_get
        testobj.select_item(lb, 'xxx')
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.selection_set with args (0,)\n")

    def test_ensure_item_visible(self, monkeypatch, capsys):
        """unittest for ReaderGui.ensure_item_visible
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.ensure_item_visible(lb, 'item')
        assert capsys.readouterr().out == "called List.see with args ('item',)\n"

    def test_clear_list_selection(self, monkeypatch, capsys):
        """unittest for ReaderGui.clear_list_selection
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.clear_list_selection(lb)
        assert capsys.readouterr().out == "called List.selection_clear with args (0, 'end')\n"

    def test_get_listitem_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_listitem_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.get_listitem_text(lb, 1) == ""
        assert capsys.readouterr().out == "called List.get with args (1,)\n"
        assert testobj.get_listitem_text(lb, 'item') == "item"
        assert capsys.readouterr().out == ""

    def test_set_listitem_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_listitem_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.set_listitem_text(lb, 1, 'text') == "text"
        assert capsys.readouterr().out == ("called List.delete with args (1,)\n"
                                           "called List.insert with args (1, 'text')\n")
        assert testobj.set_listitem_text(lb, 'item', 'text') == "text"
        assert capsys.readouterr().out == ""

    def test_get_list_itemtexts(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_itemtexts
        """
        def mock_size():
            print('called List.size')
            return 2
        def mock_get(*args):
            print('called List.get with args', args)
            return ['xxx', 'yyy'][args[0]]
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_list_itemtexts(lb) == []
        assert capsys.readouterr().out == "called List.size\n"
        lb.size = mock_size
        assert testobj.get_list_itemtexts(lb) == ['', '']
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.get with args (1,)\n")
        lb.get = mock_get
        assert testobj.get_list_itemtexts(lb) == ['xxx', 'yyy']
        assert capsys.readouterr().out == ("called List.size\n"
                                           "called List.get with args (0,)\n"
                                           "called List.get with args (1,)\n")

    def test_get_text_from_user(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_text_from_user
        """
        monkeypatch.setattr(testee, 'AskString', mocktk.MockDialog)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_text_from_user('caption', 'prompt', 'text') == ''
        assert testobj.text == ''
        assert capsys.readouterr().out == (
                "called Dialog.__init__ with args ReaderGui ('prompt', 'text') {}\n"
                "called Dialog.focus_set\n"
                "called Dialog.grab_set\n"
                "called Dialog.wait_window\n")

    def test_create_dummy_sampleitem(self, monkeypatch, capsys):
        """unittest for ReaderGui.create_dummy_sampleitem
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        assert testobj.create_dummy_sampleitem(lb, 'text') == "end"
        assert capsys.readouterr().out == ("called List.insert with args ('end', 'text')\n"
                                           "called List.see with args ('end',)\n"
                                           "called List.selection_clear with args ('end',)\n")

    def test_unselect_selected_listitems(self, monkeypatch, capsys):
        """unittest for ReaderGui.unselect_selected_listitems
        """
        def mock_curselection():
            print('called List.curselection')
            return (1, 2)
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mocktk.MockList()
        assert capsys.readouterr().out == "called List.__init__ with args () {}\n"
        testobj.unselect_selected_listitems(lb)
        assert capsys.readouterr().out == "called List.curselection\n"
        lb.curselection = mock_curselection
        testobj.unselect_selected_listitems(lb)
        assert capsys.readouterr().out == ("called List.curselection\n"
                                           "called List.selection_clear with args (1,)\n"
                                           "called List.selection_clear with args (2,)\n")

    def test_enable_field(self, monkeypatch, capsys):
        """unittest for ReaderGui.enable_field
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        widget = mocktk.MockWidget()
        assert capsys.readouterr().out == "called Widget.__init__ with args () {}\n"
        testobj.enable_field(widget, False)
        assert capsys.readouterr().out == "called Widget.state with args (['disabled'],)\n"
        testobj.enable_field(widget, True)
        assert capsys.readouterr().out == "called Widget.state with args (['!disabled'],)\n"

    def test_get_checkbox_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_checkbox_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        checkbox = mocktk.MockCheckBox()
        testobj.textvars[checkbox] = mocktk.MockStringVar()
        assert capsys.readouterr().out == ("called CheckBox.__init__ with args () {}\n"
                                           "called StringVar.__init__ with args ()\n")
        assert not testobj.get_checkbox_value(checkbox)

    def test_get_spinbox_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_spinbox_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        spinbox = mocktk.MockSpinBox()
        testobj.textvars[spinbox] = mocktk.MockIntVar()
        assert capsys.readouterr().out == ("called SpinBox.__init__ with args () {}\n"
                                           "called IntVar.__init__ with args ()\n")
        assert testobj.get_spinbox_value(spinbox) == ''

    def test_close(self, monkeypatch, capsys):
        """unittest for readerGui.close
        """
        def mock_destroy():
            print('called Tk.destroy')
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = types.SimpleNamespace(destroy=mock_destroy)
        testobj.close()
        assert capsys.readouterr().out == "called Tk.destroy\n"

    def test_start_output_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.start_output_dialog
        """
        def mock_call():
            "dummy callback"
        monkeypatch.setattr(testee.tk, 'Toplevel', mocktk.MockDialog)
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        monkeypatch.setattr(testee.ttk, 'Notebook', mocktk.MockNotebook)
        monkeypatch.setattr(testee.ttk, 'Button', mocktk.MockButton)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.root = 'root'
        testobj.close_dialog = mock_call
        testobj.prevpage = mock_call
        testobj.nextpage = mock_call
        result = testobj.start_output_dialog()
        assert isinstance(result, testee.tk.Toplevel)
        assert capsys.readouterr().out == (
                "called Dialog.__init__ with args root () {}\n"
                "called Frame.__init__ with args MockDialog () {'padding': 10}\n"
                "called Frame.grid with args"
                " () {'row': 0, 'column': 0, 'sticky': ('n', 'e', 's', 'w')}\n"
                "called Notebook.__init__ with args MockFrame () {}\n"
                "called Notebook.grid with args () {'row': 0, 'column': 0}\n"
                "called Frame.__init__ with args MockFrame () {}\n"
                "called Frame.grid with args () {'row': 1, 'column': 0}\n"
                "called Button.__init__ with args MockFrame () {'text': 'Done',"
                f" 'command': functools.partial({testobj.close_dialog}, {result})}}\n"
                "called Dialog.bind_all with args"
                f" ('<Escape>', functools.partial({testobj.close_dialog}, {result}))\n"
                "called Dialog.bind_all with args"
                f" ('<Alt-Left>', functools.partial({testobj.prevpage}, {result.nb}))\n"
                "called Dialog.bind_all with args"
                f" ('<Alt-KP_Left>', functools.partial({testobj.prevpage}, {result.nb}))\n"
                "called Dialog.bind_all with args"
                f" ('<Alt-Right>', functools.partial({testobj.nextpage}, {result.nb}))\n"
                "called Dialog.bind_all with args"
                f" ('<Alt-KP_Right>', functools.partial({testobj.nextpage}, {result.nb}))\n"
                "called Button.grid with args () {'row': 0, 'column': 0}\n")

    def test_add_page_to_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_page_to_dialog
        """
        def mock_call():
            "dummy callback"
        monkeypatch.setattr(testee.tk, 'Text', mocktk.MockText)
        dlg = mocktk.MockDialog()
        tabbed = mocktk.MockNotebook()
        assert capsys.readouterr().out == ("called Dialog.__init__ with args () {}\n"
                                           "called Notebook.__init__ with args () {}\n")
        dlg.nb = tabbed
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.set_page = mock_call
        result = testobj.add_page_to_dialog(dlg, 'title')
        assert isinstance(result, testee.tk.Text)
        assert capsys.readouterr().out == (
                "called Text.__init__ with args MockNotebook"
                " () {'font': 'TkFixedFont', 'width': 144, 'height': 50}\n"
                f"called Notebook.add with args ({result},)"
                " {'text': 'title', 'underline': 0, 'padding': 4}\n"
                "called Dialog.bind_all with args"
                f" ('<Alt-t>', functools.partial({testobj.set_page}, {dlg.nb}, {result}))\n")

    def test_add_text_to_page(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_text_to_page
        """
        page = mocktk.MockText()
        assert capsys.readouterr().out == "called Text.__init__ with args () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.add_text_to_page(page, ['text', ''])
        assert capsys.readouterr().out == (
                "called Text.insert with args ('end', 'text\\n')\n"
                "called Text.configure with args {'state': 'disabled'}\n")

    def test_send_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.send_dialog
        """
        dlg = mocktk.MockDialog()
        assert capsys.readouterr().out == "called Dialog.__init__ with args () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.send_dialog(dlg)
        assert capsys.readouterr().out == ("called Dialog.focus_set\n"
                                           "called Dialog.wait_visibility\n"
                                           "called Dialog.grab_set\n"
                                           "called Dialog.wait_window\n")

    def test_set_page(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_page
        """
        nb = mocktk.MockNotebook()
        page = mocktk.MockText()
        assert capsys.readouterr().out == ("called Notebook.__init__ with args () {}\n"
                                           "called Text.__init__ with args () {}\n")
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.set_page(nb, page)
        assert capsys.readouterr().out == f"called Notebook.select with args ({page},)\n"

    def test_nextpage(self, monkeypatch, capsys):
        """unittest for ReaderGui.nextpage
        """
        def mock_index(self, arg):
            if arg == testee.tk.CURRENT:
                return 1
            if arg == testee.tk.END:
                return 3
        def mock_index_2(self, arg):
            if arg == testee.tk.CURRENT:
                return 1
            if arg == testee.tk.END:
                return 2
        monkeypatch.setattr(mocktk.MockNotebook, 'index', mock_index)
        nb = mocktk.MockNotebook()
        assert capsys.readouterr().out == "called Notebook.__init__ with args () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.nextpage(nb)
        assert capsys.readouterr().out == "called Notebook.select with args (2,)\n"
        monkeypatch.setattr(mocktk.MockNotebook, 'index', mock_index_2)
        testobj.nextpage(nb)
        assert capsys.readouterr().out == "called Notebook.select with args (0,)\n"

    def test_prevpage(self, monkeypatch, capsys):
        """unittest for ReaderGui.prevpage
        """
        def mock_index(self, arg):
            if arg == testee.tk.CURRENT:
                return 1
            if arg == testee.tk.END:
                return 3
        def mock_index_2(self, arg):
            if arg == testee.tk.CURRENT:
                return 0
            if arg == testee.tk.END:
                return 3
        monkeypatch.setattr(mocktk.MockNotebook, 'index', mock_index)
        nb = mocktk.MockNotebook()
        assert capsys.readouterr().out == "called Notebook.__init__ with args () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.prevpage(nb)
        assert capsys.readouterr().out == "called Notebook.select with args (0,)\n"
        monkeypatch.setattr(mocktk.MockNotebook, 'index', mock_index_2)
        testobj.prevpage(nb)
        assert capsys.readouterr().out == "called Notebook.select with args (2,)\n"

    def test_close_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.close_dialog
        """
        dlg = mocktk.MockDialog()
        assert capsys.readouterr().out == "called Dialog.__init__ with args () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.close_dialog(dlg)
        assert capsys.readouterr().out == "called Dialog.destroy\n"


def test_get_shortcut_info():
    """unittest for tkgui.get_shortcut_info
    """
    # assert testee.get_shortcut_info(text) == "expected_result"
    # assert capsys.readouterr().out == ("")
    assert testee.get_shortcut_info('xyz') == (0, 'xyz', '')
    assert testee.get_shortcut_info('&xyz') == (0, 'xyz', 'x')
    assert testee.get_shortcut_info('x&yz') == (1, 'xyz', 'y')
    assert testee.get_shortcut_info('xy&z') == (2, 'xyz', 'z')


class TestAskString:
    """unittests for tkgui.AskString
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for tkgui.AskString object

        create the object skipping the normal initialization
        intercept messages during creation
        return the object so that other methods can be monkeypatched in the caller
        """
        def mock_init(self, *args):
            "stub"
            print('called AskString.__init__ with args', args)
        monkeypatch.setattr(testee.AskString, '__init__', mock_init)
        testobj = testee.AskString()
        assert capsys.readouterr().out == 'called AskString.__init__ with args ()\n'
        return testobj

    def test_init(self, monkeypatch, capsys):
        """unittest for AskString.__init__
        """
        class MockToplevel:
            "stub"
            def __init__(self):
                print('called Toplebvel.__init__')
        monkeypatch.setattr(testee.tk, 'Toplevel', MockToplevel)
        monkeypatch.setattr(testee.ttk, 'Frame', mocktk.MockFrame)
        monkeypatch.setattr(testee.ttk, 'Label', mocktk.MockLabel)
        monkeypatch.setattr(testee.ttk, 'Entry', mocktk.MockEntry)
        monkeypatch.setattr(testee.ttk, 'Button', mocktk.MockButton)
        testee.AskString('parent', 'prompt', 'text')
        assert capsys.readouterr().out == ("")

    def test_einde(self, monkeypatch, capsys):
        """unittest for AskString.einde
        """
        def mock_destroy(self):
            print('called Toplevel.destroy')
        monkeypatch.setattr(testee.tk.Toplevel, 'destroy', mock_destroy)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.text = mocktk.MockEntry()
        testobj.parent = types.SimpleNamespace()
        assert capsys.readouterr().out == "called Entry.__init__ with args () {}\n"
        testobj.einde()
        assert testobj.parent.text == ''
        assert capsys.readouterr().out == ("called Entry.get with args ()\n"
                                           "called Toplevel.destroy\n")

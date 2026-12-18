"""unittests for ./readerapp/qtgui.py
"""
import pytest
import types
from mockgui import mockqtwidgets as mockqtw
from readerapp import qtgui as testee


class TestReaderGui:
    """unittests for qtgui.ReaderGui
    """
    def setup_testobj(self, monkeypatch, capsys):
        """stub for qtgui.ReaderGui object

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
        return testobj

    def test_init(self, monkeypatch, capsys):
        """unittest for ReaderGui.__init__
        """
        monkeypatch.setattr(testee.qtw.QWidget, '__init__', mockqtw.MockWidget.__init__)
        monkeypatch.setattr(testee.qtw.QWidget, 'setWindowTitle', mockqtw.MockWidget.setWindowTitle)
        monkeypatch.setattr(testee.qtw, 'QVBoxLayout', mockqtw.MockVBoxLayout)
        testobj = testee.ReaderGui('master', 'title')
        assert isinstance(testobj.vbox, testee.qtw.QVBoxLayout)
        assert capsys.readouterr().out == ("called ReaderGui.__init__ with args () {}\n"
                                           "called ReaderGui.setWindowTitle with arg 'title'\n"
                                           "called VBox.__init__\n")

    def test_start_screen_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.start_screen_line
        """
        monkeypatch.setattr(testee.qtw, 'QHBoxLayout', mockqtw.MockHBoxLayout)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert isinstance(testobj.start_screen_line(), testee.qtw.QHBoxLayout)
        assert capsys.readouterr().out == ("called HBox.__init__\n"
                                           "called HBox.addStretch with args ()\n")
        assert isinstance(testobj.start_screen_line(margin=10), testee.qtw.QHBoxLayout)
        assert capsys.readouterr().out == ("called HBox.__init__\n"
                                           "called HBox.addSpacing with args (10,)\n")

    def test_end_screen_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.end_screen_line
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        testobj.vbox = mockqtw.MockVBoxLayout()
        assert capsys.readouterr().out == "called HBox.__init__\ncalled VBox.__init__\n"
        testobj.end_screen_line(hbox)
        assert capsys.readouterr().out == ("called HBox.addStretch with args ()\n"
                                           "called VBox.addLayout with args HBox ()\n")
        testobj.end_screen_line(hbox, margin=10)
        assert capsys.readouterr().out == ("called HBox.addSpacing with args (10,)\n"
                                           "called VBox.addLayout with args HBox ()\n")

    def test_add_selector_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_selector_to_line
        """
        monkeypatch.setattr(testee.qtw, 'QLabel', mockqtw.MockLabel)
        monkeypatch.setattr(testee.qtw, 'QComboBox', mockqtw.MockComboBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        result = testobj.add_selector_to_line(hbox, 'caption', ['items'], 'callback')
        assert isinstance(result, testee.qtw.QComboBox)
        assert capsys.readouterr().out == (
                "called HBox.__init__\n"
                f"called Label.__init__ with args ('caption', {testobj})\n"
                "called HBox.addWidget with args Label () {}\n"
                "called ComboBox.__init__\n"
                "called ComboBox.setEditable with arg `True`\n"
                "called ComboBox.addItems with arg ['items']\n"
                "called Signal.connect with args ('callback',)\n"
                "called HBox.addWidget with args ComboBox () {}\n")

    def test_add_button_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_button_to_line
        """
        monkeypatch.setattr(testee.qtw, 'QPushButton', mockqtw.MockPushButton)
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        testobj.add_button_to_line(hbox, 'caption', 'callback')
        assert capsys.readouterr().out == (
                "called HBox.__init__\n"
                f"called PushButton.__init__ with args ('caption', {testobj}) {{}}\n"
                "called Signal.connect with args ('callback',)\n"
                "called HBox.addWidget with args PushButton () {}\n")

    def test_add_text_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_text_to_line
        """
        monkeypatch.setattr(testee.qtw, 'QLabel', mockqtw.MockLabel)
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        result = testobj.add_text_to_line(hbox, 'caption')
        assert isinstance(result, testee.qtw.QLabel)
        assert capsys.readouterr().out == (
                "called HBox.__init__\n"
                f"called Label.__init__ with args ('caption', {testobj})\n"
                "called HBox.addWidget with args Label () {}\n")

    def test_add_textfield_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_textfield_to_line
        """
        monkeypatch.setattr(testee.qtw, 'QLineEdit', mockqtw.MockLineEdit)
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        result = testobj.add_textfield_to_line(hbox, 'value')
        assert isinstance(result, testee.qtw.QLineEdit)
        assert capsys.readouterr().out == (
                "called HBox.__init__\n"
                f"called LineEdit.__init__ with args ('value', {testobj})\n"
                "called LineEdit.setMinimumWidth with arg `300`\n"
                "called HBox.addWidget with args LineEdit () {}\n")

    def test_start_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.start_column
        """
        monkeypatch.setattr(testee.qtw, 'QVBoxLayout', mockqtw.MockVBoxLayout)
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        assert capsys.readouterr().out == "called HBox.__init__\n"
        assert isinstance(testobj.start_column(hbox), testee.qtw.QVBoxLayout)
        assert capsys.readouterr().out == ("called VBox.__init__\n"
                                           "called VBox.addStretch with args ()\n")
        assert isinstance(testobj.start_column(hbox, margin=10), testee.qtw.QVBoxLayout)
        assert capsys.readouterr().out == ("called VBox.__init__\n"
                                           "called VBox.addSpacing with args (10,)\n")

    def test_end_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.end_column
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        col = mockqtw.MockVBoxLayout()
        assert capsys.readouterr().out == "called HBox.__init__\ncalled VBox.__init__\n"
        testobj.end_column(col, hbox)
        assert capsys.readouterr().out == ("called VBox.addStretch with args ()\n"
                                           "called HBox.addLayout with args VBox ()\n")
        testobj.end_column(col, hbox, margin=10)
        assert capsys.readouterr().out == ("called VBox.addSpacing with args (10,)\n"
                                           "called HBox.addLayout with args VBox ()\n")

    def test_add_text_to_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_text_to_column
        """
        monkeypatch.setattr(testee.qtw, 'QLabel', mockqtw.MockLabel)
        testobj = self.setup_testobj(monkeypatch, capsys)
        col = mockqtw.MockVBoxLayout()
        assert capsys.readouterr().out == "called VBox.__init__\n"
        testobj.add_text_to_column(col, 'caption')
        assert capsys.readouterr().out == (
                f"called Label.__init__ with args ('caption', {testobj})\n"
                "called VBox.addWidget with args Label () {}\n")

    def test_add_buttons_to_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_buttons_to_column
        """
        monkeypatch.setattr(testee.qtw, 'QPushButton', mockqtw.MockPushButton)
        testobj = self.setup_testobj(monkeypatch, capsys)
        col = mockqtw.MockVBoxLayout()
        assert capsys.readouterr().out == "called VBox.__init__\n"
        results = testobj.add_buttons_to_column(col, [('x', 'callback1'), ('y', 'callback2')])
        assert isinstance(results[0], testee.qtw.QPushButton)
        assert isinstance(results[1], testee.qtw.QPushButton)
        assert capsys.readouterr().out == (
                f"called PushButton.__init__ with args ('x', {testobj}) {{}}\n"
                "called Signal.connect with args ('callback1',)\n"
                "called VBox.addWidget with args PushButton () {}\n"
                f"called PushButton.__init__ with args ('y', {testobj}) {{}}\n"
                "called Signal.connect with args ('callback2',)\n"
                "called VBox.addWidget with args PushButton () {}\n")

    def test_add_list_to_column(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_list_to_column
        """
        monkeypatch.setattr(testee.qtw, 'QListWidget', mockqtw.MockListBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        col = mockqtw.MockVBoxLayout()
        assert capsys.readouterr().out == "called VBox.__init__\n"
        result = testobj.add_list_to_column(col)
        assert isinstance(result, testee.qtw.QListWidget)
        assert capsys.readouterr().out == ("called List.__init__\n"
                                           "called ListBox.setSelectionMode\n"
                                           "called VBox.addWidget with args ListBox () {}\n")

    def test_add_grid_to_line(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_grid_to_line
        """
        monkeypatch.setattr(testee.qtw, 'QGridLayout', mockqtw.MockGridLayout)
        testobj = self.setup_testobj(monkeypatch, capsys)
        hbox = mockqtw.MockHBoxLayout()
        assert capsys.readouterr().out == "called HBox.__init__\n"
        assert isinstance(testobj.add_grid_to_line(hbox), testee.qtw.QGridLayout)
        assert capsys.readouterr().out == ("called Grid.__init__\n"
                                           "called HBox.addLayout with args Grid ()\n")

    def test_add_checkbox_to_grid(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_checkbox_to_grid
        """
        monkeypatch.setattr(testee.qtw, 'QCheckBox', mockqtw.MockCheckBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        gbox = mockqtw.MockGridLayout()
        assert capsys.readouterr().out == "called Grid.__init__\n"
        result = testobj.add_checkbox_to_grid(gbox, 'row', 'col', 'caption')
        assert isinstance(result, testee.qtw.QCheckBox)
        assert capsys.readouterr().out == (
                f"called CheckBox.__init__ with args ('caption', {testobj}) {{}}\n"
                "called Grid.addWidget with args CheckBox ('row', 'col') {}\n")

    def test_add_spinbox_to_grid(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_spinbox_to_grid
        """
        monkeypatch.setattr(testee.qtw, 'QHBoxLayout', mockqtw.MockHBoxLayout)
        monkeypatch.setattr(testee.qtw, 'QLabel', mockqtw.MockLabel)
        monkeypatch.setattr(testee.qtw, 'QSpinBox', mockqtw.MockSpinBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        gbox = mockqtw.MockGridLayout()
        assert capsys.readouterr().out == "called Grid.__init__\n"
        result = testobj.add_spinbox_to_grid(gbox, 'row', 'col', 'start', 'step', 'before', 'after')
        assert isinstance(result, testee.qtw.QSpinBox)
        assert capsys.readouterr().out == (
                "called HBox.__init__\n"
                "called Label.__init__ with args ('before',)\n"
                "called HBox.addWidget with args Label () {}\n"
                "called SpinBox.__init__\n"
                "called SpinBox.setValue with arg 'start'\n"
                "called SpinBox.setSingleStep with arg 'step'\n"
                "called HBox.addWidget with args SpinBox () {}\n"
                "called Label.__init__ with args ('after',)\n"
                "called HBox.addWidget with args Label () {}\n"
                "called Grid.addLayout with args HBox ('row', 'col')\n")

    def test_finalize_screen(self, monkeypatch, capsys):
        """unittest for ReaderGui.finalize_screen
        """
        monkeypatch.setattr(testee.qtw.QWidget, 'setLayout', mockqtw.MockWidget.setLayout)
        monkeypatch.setattr(testee.qtw.QWidget, 'show', mockqtw.MockWidget.show)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.vbox = mockqtw.MockVBoxLayout()
        focusfield = mockqtw.MockWidget()
        assert capsys.readouterr().out == ("called VBox.__init__\n"
                                           "called Widget.__init__ with args () {}\n")
        testobj.finalize_screen(focusfield)
        assert capsys.readouterr().out == ("called ReaderGui.setLayout with arg VBox\n"
                                           "called Widget.setFocus\n"
                                           "called ReaderGui.show\n")

    def test_create_action(self, monkeypatch, capsys):
        """unittest for ReaderGui.create_action
        """
        monkeypatch.setattr(testee.gui, 'QAction', mockqtw.MockAction)
        monkeypatch.setattr(testee.qtw.QWidget, 'addAction', mockqtw.MockWidget.addAction)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.create_action('name', 'shortcut', 'callback')
        assert capsys.readouterr().out == (
                f"called Action.__init__ with args ('name', {testobj})\n"
                "called Action.setShortcut with arg `shortcut`\n"
                "called Signal.connect with args ('callback',)\n"
                "called ReaderGui.addAction\n")

    def test_go(self, monkeypatch, capsys):
        """unittest for ReaderGui.go
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.app = mockqtw.MockApplication()
        assert capsys.readouterr().out == "called Application.__init__\n"
        with pytest.raises(SystemExit):
            testobj.go()
        assert capsys.readouterr().out == ("called Application.exec\n")

    def test_set_waiting_cursor(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_waiting_cursor
        """
        monkeypatch.setattr(testee.gui, 'QCursor', mockqtw.MockCursor)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.app = mockqtw.MockApplication()
        assert capsys.readouterr().out == "called Application.__init__\n"
        testobj.set_waiting_cursor()
        assert capsys.readouterr().out == (
                "called Cursor.__init__ with arg CursorShape.WaitCursor\n"
                "called Application.setOverrideCursor with arg Cursor\n")

    def test_unset_waiting_cursor(self, monkeypatch, capsys):
        """unittest for ReaderGui.unset_waiting_cursor
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.app = mockqtw.MockApplication()
        assert capsys.readouterr().out == "called Application.__init__\n"
        testobj.unset_waiting_cursor()
        assert capsys.readouterr().out == ("called Application.restoreOverrideCursor\n")

    def test_set_focus_to(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_focus_to
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        widget = mockqtw.MockWidget()
        assert capsys.readouterr().out == "called Widget.__init__ with args () {}\n"
        testobj.set_focus_to(widget)
        assert capsys.readouterr().out == "called Widget.setFocus\n"

    def test_clear_listbox(self, monkeypatch, capsys):
        """unittest for ReaderGui.clear_listbox
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        testobj.clear_listbox(lb)
        assert capsys.readouterr().out == "called List.clear\n"

    def test_populate_listbox(self, monkeypatch, capsys):
        """unittest for ReaderGui.populate_listbox
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        testobj.populate_listbox(lb, ['values'])
        assert capsys.readouterr().out == "called List.addItems with arg `['values']`\n"

    def test_get_selector_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_selector_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cmb = mockqtw.MockComboBox()
        assert capsys.readouterr().out == "called ComboBox.__init__\n"
        assert testobj.get_selector_text(cmb) == "current text"
        assert capsys.readouterr().out == "called ComboBox.currentText\n"

    def test_set_selector_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_selector_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cmb = mockqtw.MockComboBox()
        assert capsys.readouterr().out == "called ComboBox.__init__\n"
        testobj.set_selector_text(cmb, 'text')
        assert capsys.readouterr().out == "called ComboBox.setEditText with arg `text`\n"

    def test_add_item_to_selector(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_item_to_selector
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cmb = mockqtw.MockComboBox()
        assert capsys.readouterr().out == "called ComboBox.__init__\n"
        testobj.add_item_to_selector(cmb, 'item')
        assert capsys.readouterr().out == "called ComboBox.insertItem with args (0, item)\n"

    def test_get_filename_to_open(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_filename_to_open
        """
        monkeypatch.setattr(testee.qtw, 'QFileDialog', mockqtw.MockFileDialog)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_filename_to_open('caption', 'default', 'filtertext') == ""
        assert capsys.readouterr().out == (
                "called FileDialog.getOpenFileName with args"
                f" {testobj} ('caption', 'default', 'filtertext') {{}}\n")

    def test_get_directory(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_directory
        """
        monkeypatch.setattr(testee.qtw, 'QFileDialog', mockqtw.MockFileDialog)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_directory('caption', 'default') == ""
        assert capsys.readouterr().out == ("called FileDialog.getExistingDirectory with args"
                                           f" {testobj} ('caption', 'default') {{}}\n")

    def test_show_message(self, monkeypatch, capsys):
        """unittest for ReaderGui.show_message
        """
        monkeypatch.setattr(testee.qtw, 'QMessageBox', mockqtw.MockMessageBox)
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.show_message('caption', 'message')
        assert capsys.readouterr().out == (
                f"called MessageBox.information with args `{testobj}` `caption` `message`\n")

    def test_set_textfield_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_textfield_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        textfield = mockqtw.MockLineEdit()
        assert capsys.readouterr().out == "called LineEdit.__init__ with args ()\n"
        testobj.set_textfield_value(textfield, 'text')
        assert capsys.readouterr().out == "called LineEdit.setText with arg `text`\n"

    def test_get_textfield_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_textfield_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        textfield = mockqtw.MockLineEdit()
        assert capsys.readouterr().out == "called LineEdit.__init__ with args ()\n"
        assert testobj.get_textfield_value(textfield) == ''
        assert capsys.readouterr().out == "called LineEdit.text\n"

    def test_get_list_selected_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_selected_item
        """
        def mock_current(*args):
            print('called List.currentItem')
            return None
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert capsys.readouterr().out == ""
        assert testobj.get_list_selected_item(lb) == "current item"
        assert capsys.readouterr().out == "called List.currentItem\n"
        lb.currentItem = mock_current
        assert testobj.get_list_selected_item(lb) is None
        assert capsys.readouterr().out == ("called List.currentItem\n"
                                           "called List.item with arg 0\n")

    def test_get_list_itemcount(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_itemcount
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert testobj.get_list_itemcount(lb) == 0
        assert capsys.readouterr().out == ("called len() on List\n")

    def test_set_list_selected_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_list_selected_item
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        item = mockqtw.MockListItem()
        assert capsys.readouterr().out == "called List.__init__\ncalled ListItem.__init__\n"
        testobj.set_list_selected_item(lb, item)
        assert capsys.readouterr().out == ("called List.setCurrentItem\n"
                                           "called ListItem.setSelected with arg `True` for ``\n")

    def test_get_list_selection(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_selection
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert testobj.get_list_selection(lb) is None
        assert capsys.readouterr().out == "called List.selectedItems\n"

    def test_get_selected_rowindex(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_selected_rowindex
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert testobj.get_selected_rowindex(lb, 'item') == "item"
        assert capsys.readouterr().out == "called List.row with arg `item`\n"

    def test_remove_from_list_by_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.remove_from_list_by_item
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert testobj.remove_from_list_by_item(lb, 'item') is None
        assert capsys.readouterr().out == ("called List.row with arg `item`\n"
                                           "called List.takeItem with arg `item`\n")

    def test_remove_from_list_by_index(self, monkeypatch, capsys):
        """unittest for ReaderGui.remove_from_list_by_index
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert testobj.remove_from_list_by_index(lb, 'index') is None
        assert capsys.readouterr().out == "called List.takeItem with arg `index`\n"

    def test_insert_listitem(self, monkeypatch, capsys):
        """unittest for ReaderGui.insert_listitem
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        testobj.insert_listitem(lb, 'item')
        assert capsys.readouterr().out == "called List.addItem with arg `item`\n"
        testobj.insert_listitem(lb, 'item', 'index')
        assert capsys.readouterr().out == "called List.insertItem with args (index, item)\n"
        testobj.insert_listitem(lb, 'item', 0)
        assert capsys.readouterr().out == "called List.insertItem with args (0, item)\n"

    def test_select_item(self, monkeypatch, capsys):
        """unittest for ReaderGui.select_item
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        item = mockqtw.MockListItem()
        assert capsys.readouterr().out == "called List.__init__\ncalled ListItem.__init__\n"
        testobj.select_item(lb, item)
        assert capsys.readouterr().out == "called ListItem.setSelected with arg `True` for ``\n"

    def test_ensure_item_visible(self, monkeypatch, capsys):
        """unittest for ReaderGui.ensure_item_visible
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        testobj.ensure_item_visible(lb, 1)
        assert capsys.readouterr().out == ("called List.item with arg 1\n"
                                           "called List.scrollToItem with arg `None`\n")

    def test_clear_list_selection(self, monkeypatch, capsys):
        """unittest for ReaderGui.clear_list_selection
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        testobj.clear_list_selection(lb)
        assert capsys.readouterr().out == "called ListBox.setSelection\n"

    def test_get_listitem_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_listitem_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        item = mockqtw.MockListItem()
        assert capsys.readouterr().out == "called List.__init__\ncalled ListItem.__init__\n"
        assert testobj.get_listitem_text(lb, item) == ""
        assert capsys.readouterr().out == ("called ListItem.text\n")

    def test_set_listitem_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.set_listitem_text
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        item = mockqtw.MockListItem()
        assert capsys.readouterr().out == "called List.__init__\ncalled ListItem.__init__\n"
        assert testobj.set_listitem_text(lb, item, 'text') == item
        assert capsys.readouterr().out == ("called ListItem.setText with arg 'text'\n")

    def test_get_text_from_user(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_text_from_user
        """
        monkeypatch.setattr(testee.qtw, 'QInputDialog', mockqtw.MockInputDialog)
        testobj = self.setup_testobj(monkeypatch, capsys)
        assert testobj.get_text_from_user('caption', 'prompt', 'text') == ""
        assert capsys.readouterr().out == (
                "called InputDialog.getText with args"
                f" {testobj} ('caption', 'prompt') {{'text': 'text'}}\n")

    def test_get_list_itemtexts(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_list_itemtexts
        """
        def mock_len(self):
            print("called len() on List")
            return 2
        def mock_item(self, row):
            print(f"called List.item with arg {row}")
            return mockqtw.MockListItem(f'item{row + 1}')
        monkeypatch.setattr(mockqtw.MockListBox, '__len__', mock_len)
        monkeypatch.setattr(mockqtw.MockListBox, 'item', mock_item)
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        assert capsys.readouterr().out == "called List.__init__\n"
        assert testobj.get_list_itemtexts(lb) == ['item1', 'item2']
        assert capsys.readouterr().out == ("called len() on List\n"
                                           "called List.item with arg 0\n"
                                           "called ListItem.__init__ with args ('item1',)\n"
                                           "called ListItem.text\n"
                                           "called List.item with arg 1\n"
                                           "called ListItem.__init__ with args ('item2',)\n"
                                           "called ListItem.text\n")

    def test_create_dummy_sampleitem(self, monkeypatch, capsys):
        """unittest for ReaderGui.create_dummy_sampleitem
        """
        def mock_item(self):
            print('called List.currentItem')
            return item
        monkeypatch.setattr(testee.qtw, 'QListWidgetItem', mockqtw.MockListItem)
        monkeypatch.setattr(mockqtw.MockListBox, 'currentItem', mock_item)
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        item = mockqtw.MockListItem()
        assert capsys.readouterr().out == "called List.__init__\ncalled ListItem.__init__\n"
        result = testobj.create_dummy_sampleitem(lb, 'text')
        assert isinstance(result, testee.qtw.QListWidgetItem)
        assert capsys.readouterr().out == ("called ListItem.__init__ with args ('text',)\n"
                                           f"called List.addItem with arg `{result}`\n"
                                           f"called List.scrollToItem with arg `{result}`\n"
                                           "called List.currentItem\n"
                                           "called ListItem.setSelected with arg `False` for ``\n")

    def test_unselect_selected_listitems(self, monkeypatch, capsys):
        """unittest for ReaderGui.unselect_selected_listitems
        """
        def mock_selected(self):
            print('called List.selectedItems')
            return [item1, item2]
        monkeypatch.setattr(mockqtw.MockListBox, 'selectedItems', mock_selected)
        testobj = self.setup_testobj(monkeypatch, capsys)
        lb = mockqtw.MockListBox()
        item1 = mockqtw.MockListItem('xxx')
        item2 = mockqtw.MockListItem('yyy')
        assert capsys.readouterr().out == ("called List.__init__\n"
                                           "called ListItem.__init__ with args ('xxx',)\n"
                                           "called ListItem.__init__ with args ('yyy',)\n")
        testobj.unselect_selected_listitems(lb)
        assert capsys.readouterr().out == (
                "called List.selectedItems\n"
                "called ListItem.setSelected with arg `False` for `xxx`\n"
                "called ListItem.setSelected with arg `False` for `yyy`\n")

    def test_enable_field(self, monkeypatch, capsys):
        """unittest for ReaderGui.enable_field
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        widget = mockqtw.MockWidget()
        assert capsys.readouterr().out == "called Widget.__init__ with args () {}\n"
        testobj.enable_field(widget, 'value')
        assert capsys.readouterr().out == "called Widget.setEnabled with arg value\n"

    def test_get_checkbox_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_checkbox_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        cb = mockqtw.MockCheckBox()
        assert capsys.readouterr().out == "called CheckBox.__init__ with args () {}\n"
        assert not testobj.get_checkbox_value(cb)
        assert capsys.readouterr().out == "called CheckBox.isChecked\n"

    def test_get_spinbox_value(self, monkeypatch, capsys):
        """unittest for ReaderGui.get_spinbox_value
        """
        testobj = self.setup_testobj(monkeypatch, capsys)
        sb = mockqtw.MockSpinBox()
        assert capsys.readouterr().out == "called SpinBox.__init__\n"
        assert not testobj.get_spinbox_value(sb)
        assert capsys.readouterr().out == "called SpinBox.value\n"

    def test_start_output_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.start_output_dialog
        """
        monkeypatch.setattr(testee.qtw, 'QDialog', mockqtw.MockDialog)
        monkeypatch.setattr(testee.qtw, 'QVBoxLayout', mockqtw.MockVBoxLayout)
        monkeypatch.setattr(testee.qtw, 'QHBoxLayout', mockqtw.MockHBoxLayout)
        monkeypatch.setattr(testee.qtw, 'QTabWidget', mockqtw.MockTabWidget)
        monkeypatch.setattr(testee.qtw, 'QPushButton', mockqtw.MockPushButton)
        testobj = self.setup_testobj(monkeypatch, capsys)
        result = testobj.start_output_dialog()
        assert isinstance(result, testee.qtw.QDialog)
        assert capsys.readouterr().out == (
                f"called Dialog.__init__ with args {testobj} () {{}}\n"
                "called VBox.__init__\n"
                "called Dialog.setLayout with arg VBox\n"
                "called TabWidget.__init__\n"
                "called VBox.addWidget with args TabWidget () {}\n"
                "called HBox.__init__\n"
                "called HBox.addStretch with args ()\n"
                "called PushButton.__init__ with args ('&Done',) {}\n"
                f"called Signal.connect with args ({result.close},)\n"
                "called HBox.addWidget with args PushButton () {}\n"
                "called HBox.addStretch with args ()\n"
                "called VBox.addLayout with args HBox ()\n"
                "called Dialog.resize with args (1160, 800)\n")

    def test_add_page_to_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_page_to_dialog
        """
        def mock_setup(arg):
            print(f'called ReaderGui._setup_text with arg {arg}')
        monkeypatch.setattr(testee.qsci, 'QsciScintilla', mockqtw.MockEditorWidget)
        tabbed = mockqtw.MockTabWidget()
        dlg = types.SimpleNamespace(nb=tabbed)
        assert capsys.readouterr().out == "called TabWidget.__init__\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._setup_text = mock_setup
        result = testobj.add_page_to_dialog(dlg, 'title')
        assert isinstance(result, testee.qsci.QsciScintilla)
        assert capsys.readouterr().out == (
                f"called Editor.__init__ with args (namespace(nb={tabbed}),)\n"
                f"called ReaderGui._setup_text with arg {result}\n"
                f"called TabWidget.addTab with args `{result}` `title`\n")

    def test_setup_text(self, monkeypatch, capsys):
        """unittest for ReaderGui.setup_text
        """
        monkeypatch.setattr(testee.gui, 'QFont', mockqtw.MockFont)
        monkeypatch.setattr(testee.gui, 'QColor', mockqtw.MockColor)
        textfield = mockqtw.MockEditorWidget()
        assert capsys.readouterr().out == "called Editor.__init__\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj._setup_text(textfield)
        assert capsys.readouterr().out == (
                "called Font.__init__\n"
                "called Font.setFamily\n"
                "called Font.setFixedPitch with arg `True`\n"
                "called Font.setPointSize\ncalled Editor.setFont\n"
                "called Editor.setWrapMode with arg `WrapMode.WrapWord`\n"
                "called Editor.setCaretLineVisible with arg `True`\n"
                "called Editor.setCaretLineBackgroundColor with arg 'color #ffe4e4'\n")

    def test_add_text_to_page(self, monkeypatch, capsys):
        """unittest for ReaderGui.add_text_to_page
        """
        page = mockqtw.MockEditorWidget()
        assert capsys.readouterr().out == "called Editor.__init__\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.add_text_to_page(page, ['text', ''])
        assert capsys.readouterr().out == ("called Editor.setText with arg `text\n`\n"
                                           "called Editor.setReadOnly with arg `True`\n")

    def test_send_dialog(self, monkeypatch, capsys):
        """unittest for ReaderGui.send_dialog
        """
        dlg = mockqtw.MockDialog()
        assert capsys.readouterr().out == "called Dialog.__init__ with args None () {}\n"
        testobj = self.setup_testobj(monkeypatch, capsys)
        testobj.send_dialog(dlg)
        assert capsys.readouterr().out == "called Dialog.exec\n"

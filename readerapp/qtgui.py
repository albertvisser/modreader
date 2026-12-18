"""
ModReader - code to realize the gui part using PyQt
"""
import sys
import PyQt6.QtWidgets as qtw
import PyQt6.QtGui as gui
import PyQt6.QtCore as core
import PyQt6.Qsci as qsci  # scintilla


class ReaderGui(qtw.QWidget):
    """Main screen for the application
    """
    def __init__(self, master, title):
        self.app = qtw.QApplication(sys.argv)
        super().__init__()
        self.setWindowTitle(title)
        self.vbox = qtw.QVBoxLayout()

        # # this should enable tabbing, but apparently it doesn't?
        # self.setFocusPolicy(core.Qt.FocusPolicy.StrongFocus)

    def start_screen_line(self, margin=0, **kwargs):
        "start a new line on the screen and return a reference to it"
        hbox = qtw.QHBoxLayout()
        if margin:
            hbox.addSpacing(margin)
        else:
            hbox.addStretch()
        return hbox

    def end_screen_line(self, hbox, margin=0, **kwargs):
        "finish the line and add it to the screen container"
        if margin:
            hbox.addSpacing(margin)
        else:
            hbox.addStretch()
        self.vbox.addLayout(hbox)

    def add_selector_to_line(self, hbox, caption, items, callback):
        "add a title and a selection box to a screen line and return a reference to the selector"
        hbox.addWidget(qtw.QLabel(caption, self))
        select = qtw.QComboBox(self)
        select.setEditable(True)
        select.addItems(items)
        # select.setEditText(self.filenaam)
        select.editTextChanged.connect(callback)
        hbox.addWidget(select)
        return select

    def add_button_to_line(self, hbox, caption, callback):
        "add a button to a screen line"
        button = qtw.QPushButton(caption, self)
        button.clicked.connect(callback)
        hbox.addWidget(button)

    def add_text_to_line(self, hbox, caption):
        "add some fixed text to a screen line and return a reference to it"
        fld = qtw.QLabel(caption, self)
        hbox.addWidget(fld)
        return fld

    def add_textfield_to_line(self, hbox, value):
        "add a field for text input to a screen line and return a reference to it"
        fld = qtw.QLineEdit(value, self)
        fld.setMinimumWidth(300)
        hbox.addWidget(fld)
        return fld

    def start_column(self, hbox, margin=0):
        """add a vertical container and return a reference to it
        """
        col = qtw.QVBoxLayout()
        if margin:
            col.addSpacing(margin)
        else:
            col.addStretch()
        return col

    def end_column(self, col, hbox, margin=0):
        "end a vertical container"
        if margin:
            col.addSpacing(margin)
        else:
            col.addStretch()
        hbox.addLayout(col)

    def add_text_to_column(self, col, caption):
        "add some fixed text to a screen column"
        col.addWidget(qtw.QLabel(caption, self))

    def add_buttons_to_column(self, col, buttondefs):
        "add some buttons to a column and return a list containing references to them"
        button_list = []
        for caption, callback in buttondefs:
            button = qtw.QPushButton(caption, self)
            button.clicked.connect(callback)
            col.addWidget(button)
            button_list.append(button)
        return button_list

    def add_list_to_column(self, col):
        "add a listbox to a column and return a reference to it"
        listbox = qtw.QListWidget(self)
        listbox.setSelectionMode(qtw.QAbstractItemView.SelectionMode.ExtendedSelection)
        col.addWidget(listbox)
        return listbox

    def add_grid_to_line(self, hbox):
        "add a grid container to a screen line and return a reference to it"
        gbox = qtw.QGridLayout()
        hbox.addLayout(gbox)
        return gbox

    def add_checkbox_to_grid(self, gbox, row, col, caption):
        "add a checkbox to a grid and return a reference to it"
        checkbox = qtw.QCheckBox(caption, self)
        gbox.addWidget(checkbox, row, col)
        return checkbox

    def add_spinbox_to_grid(self, gbox, row, col, start, step, text_before, text_after):
        "add a spinbox with preceding and following text it to a grid and return a reference to it"
        hbox = qtw.QHBoxLayout()
        hbox.addWidget(qtw.QLabel(text_before))
        spinner = qtw.QSpinBox()
        spinner.setValue(start)
        spinner.setSingleStep(step)
        hbox.addWidget(spinner)
        hbox.addWidget(qtw.QLabel(text_after))
        gbox.addLayout(hbox, row, col)
        return spinner

    def finalize_screen(self, focusfield):
        "add the screen container to the app, set focus to the given field and show the screen"
        self.setLayout(self.vbox)
        focusfield.setFocus()
        self.show()

    def create_action(self, name, shortcut, callback):
        """assign actions to keystroke combinations
        """
        act = gui.QAction(name, self)
        act.setShortcut(shortcut)
        act.triggered.connect(callback)
        self.addAction(act)

    def go(self):
        "run the event loop until the user terminates it"
        sys.exit(self.app.exec())

    def set_waiting_cursor(self):
        "change the cursor to a busy cursor"
        self.app.setOverrideCursor(gui.QCursor(core.Qt.CursorShape.WaitCursor))

    def unset_waiting_cursor(self):
        "reset the busy cursor to its previous value"
        self.app.restoreOverrideCursor()

    def set_focus_to(self, widget):
        """Move focus to a field on the screen
        """
        widget.setFocus()

    def get_selector_text(self, cb):
        "return the selected item in a selction box"
        return cb.currentText()

    def set_selector_text(self, cb, text):
        "select an item in a selection box"
        cb.setEditText(text)

    def add_item_to_selector(self, cb, item):
        "add a choice to a section box"
        cb.insertItem(0, item)

    def get_filename_to_open(self, caption, default, filtertext):
        "ask for the namen of a(n existing) file"
        return qtw.QFileDialog.getOpenFileName(self, caption, default, filtertext)[0]

    def get_directory(self, caption, default):
        "ask for a directory"
        return qtw.QFileDialog.getExistingDirectory(self, caption, default)

    def show_message(self, caption, message):
        "pop up a dialog with a message to the user"
        qtw.QMessageBox.information(self, caption, message)

    def set_textfield_value(self, textfield, text):
        "set the value for a text input field"
        textfield.setText(text)

    def get_textfield_value(self, textfield):
        "return the value from a text input field"
        return textfield.text()

    def clear_listbox(self, lb):
        """clear out a listbox
        """
        lb.clear()

    def populate_listbox(self, lb, values):
        """fill a listbox with series of values
        """
        lb.addItems(values)

    def get_list_itemcount(self, lb):
        "return the number of items in a list"
        return len(lb)

    def get_list_selected_item(self, lb):
        "return the focused item in a list"
        item = lb.currentItem()
        if not item:
            item = lb.item(0)
        return item

    def set_list_selected_item(self, lb, item):
        "mark the given listbox item as selected"
        lb.setCurrentItem(item)
        item.setSelected(True)

    def get_list_selection(self, lb):
        "return the selected items for a given listbox"
        return lb.selectedItems()

    def get_selected_rowindex(self, lb, item):
        "return the sequence number of an item in the list"
        return lb.row(item)

    def remove_from_list_by_item(self, lb, item):
        "remove the item with a given text from a list"
        return lb.takeItem(lb.row(item))

    def remove_from_list_by_index(self, lb, index):
        "remove the nth item from a list"
        return lb.takeItem(index)

    def insert_listitem(self, lb, item, index=None):
        "insert an item into a list"
        if index is None:
            lb.addItem(item)
        else:
            lb.insertItem(index, item)

    def select_item(self, lb, item):
        """select a list item

        lb is voor api compatibility
        """
        item.setSelected(True)

    def ensure_item_visible(self, lb, item):
        "make sure a list item can be seen"
        lb.scrollToItem(lb.item(item))  # note: argument is an index

    def clear_list_selection(self, lb):
        "clear the selection in a listbox"
        lb.clearSelection()

    def get_listitem_text(self, lb, item):
        """return the text of a list item

        lb is voor api compatibility
        """
        return item.text()

    def set_listitem_text(self, lb, item, text):
        """set the text for a list item

        lb is voor api compatibility
        """
        item.setText(text)
        return item

    def get_list_itemtexts(self, lb):
        "return a list with the texts of all the items in a listbox"
        return [lb.item(x).text() for x in range(len(lb))]

    def get_text_from_user(self, caption, prompt, text):
        "pop up a dialog to ask for some text input"
        text, ok = qtw.QInputDialog.getText(self, caption, prompt, text=text)
        return text if ok else ''

    def create_dummy_sampleitem(self, lb, text):
        "add a new list item, make it visible and select it"
        new = qtw.QListWidgetItem(text)
        lb.addItem(new)
        lb.scrollToItem(new)
        lb.currentItem().setSelected(False)
        return new

    def unselect_selected_listitems(self, lb):
        "clear the selection in a listbox"
        for item in lb.selectedItems():
            item.setSelected(False)

    def enable_field(self, widget, value):
        "make a field available for input (or not)"
        widget.setEnabled(value)

    def get_checkbox_value(self, checkbox):
        "return the state of a checkbox"
        return checkbox.isChecked()

    def get_spinbox_value(self, spinbox):
        "return the value in a spinbox"
        return spinbox.value()

    def start_output_dialog(self):
        """create dialog to show output
        """
        dlg = qtw.QDialog(self)
        vbox = qtw.QVBoxLayout()
        dlg.setLayout(vbox)
        dlg.nb = qtw.QTabWidget(dlg)
        vbox.addWidget(dlg.nb)
        hbox = qtw.QHBoxLayout()
        hbox.addStretch()
        btn = qtw.QPushButton('&Done')
        btn.clicked.connect(dlg.close)
        hbox.addWidget(btn)
        hbox.addStretch()
        vbox.addLayout(hbox)
        dlg.resize(1160, 800)
        return dlg

    def add_page_to_dialog(self, dlg, title):
        """create a page with a text field
        """
        newpage = qsci.QsciScintilla(dlg)
        self._setup_text(newpage)
        dlg.nb.addTab(newpage, '&' + title)
        return newpage

    def _setup_text(self, textfield):
        "define the scintilla widget's properties"
        # Set the default font
        font = gui.QFont()
        font.setFamily('Courier')
        font.setFixedPitch(True)
        font.setPointSize(10)
        textfield.setFont(font)

        # # Enable brace matching, auto-indent, code-folding
        # textfield.setBraceMatching(qsc.QsciScintilla.BraceMatch.SloppyBraceMatch)
        # textfield.setAutoIndent(True)
        # textfield.setFolding(qsc.QsciScintilla.FoldStyle.PlainFoldStyle)
        textfield.setWrapMode(qsci.QsciScintilla.WrapMode.WrapWord)

        # Current line visible with special background color
        textfield.setCaretLineVisible(True)
        textfield.setCaretLineBackgroundColor(gui.QColor("#ffe4e4"))

    def add_text_to_page(self, page, contents):
        """enter the text for the page
        """
        page.setText('\n'.join(contents))
        page.setReadOnly(True)

    def send_dialog(self, dlg):
        """show and handle the dialog
        """
        dlg.exec()

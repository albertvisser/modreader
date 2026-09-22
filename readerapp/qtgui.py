"""
ModReader - code to realize the gui part using PyQt
"""
import sys
import os
import PyQt6.QtWidgets as qtw
import PyQt6.QtGui as gui
import PyQt6.QtCore as core




class GetDestDialog(qtw.QDialog):
    """dialog om een output filename te bepalen via tekst input of file selectie
    """
    def __init__(self, parent, text=""):
        self.parent = parent
        super().__init__(parent)
        self.resize(300, -1)
        sizer = qtw.QVBoxLayout()

        hsizer = qtw.QHBoxLayout()
        self.dest = qtw.QLineEdit(self)
        ## self.dest.setMaximumWidth(500)
        self.dest.setText(text)
        hsizer.addWidget(self.dest)
        self.button = qtw.QPushButton('Browse', self, clicked=self.browse)
        self.button.setMaximumWidth(68)
        hsizer.addWidget(self.button)
        sizer.addLayout(hsizer)

        buttonbox = qtw.QDialogButtonBox()
        buttonbox.addButton(qtw.QDialogButtonBox.StandardButton.Ok)
        buttonbox.addButton(qtw.QDialogButtonBox.StandardButton.Cancel)
        buttonbox.accepted.connect(self.accept)
        buttonbox.rejected.connect(self.reject)
        hsizer = qtw.QHBoxLayout()
        hsizer.addStretch()
        hsizer.addWidget(buttonbox)
        hsizer.addStretch()
        sizer.addLayout(hsizer)
        self.setLayout(sizer)

    def browse(self):
        """callback for the button
        """
        startdir = self.dest.text() or os.getcwd()
        path = qtw.QFileDialog.getSaveFileName(self, 'Kies een bestand', startdir)
        if path[0]:
            self.dest.setText(path[0])

    def accept(self):
        """pass the chosen name to the main screen
        """
        self.parent.newdir = self.dest.text()
        super().accept()


class ReaderGui(qtw.QWidget):
    """Main screen for the application
    """
    def __init__(self, master, title):
        self.app = qtw.QApplication(sys.argv)
        super().__init__()
        self.title = "ModReaderGui"
        self.setWindowTitle(self.title)
        self.vbox = qtw.QVBoxLayout()

        # this should enable tabbing, but apparently it doesn't?
        self.setFocusPolicy(core.Qt.FocusPolicy.StrongFocus)

    def start_screen_line(self, margin=0):
        hbox = qtw.QHBoxLayout()
        hbox.addStretch()
        return hbox

    def end_screen_line(self, hbox, margin=0):
        hbox.addStretch()
        self.vbox.addLayout(hbox)

    def add_selector_to_line(self, hbox, caption, items, callback):
        hbox.addWidget(qtw.QLabel(caption, self))
        select = qtw.QComboBox(self)
        select.setEditable(True)
        select.addItems(items)
        # select.setEditText(self.filenaam)
        select.editTextChanged.connect(callback)
        hbox.addWidget(select)
        return select

    def add_button_to_line(self, hbox, caption, callback):
        button = qtw.QPushButton(caption, self)
        button.clicked.connect(callback)
        hbox.addWidget(button)

    def add_text_to_line(self, hbox, caption):
        fld = qtw.QLabel(caption, self)
        hbox.addWidget(fld)
        return fld

    def start_column(self, margin=0):
        col = qtw.QVBoxLayout()
        if margin is not None:
            if margin:
                col.addSpacing(margin)
            else:
                col.addStretch()
        return col

    def end_column(self, col, hbox, margin=0):
        if margin is not None:
            if margin:
                col.addSpacing(margin)
            else:
                col.addStretch()
        hbox.addLayout(col)

    def add_text_to_column(self, col, caption):
        col.addWidget(qtw.QLabel(caption, self))

    def add_buttons_to_column(self, col, buttondefs):
        button_list = []
        for caption, callback in buttondefs:
            button = qtw.QPushButton(caption, self)
            button.clicked.connect(callback)
            col.addWidget(button)
            button_list.append(button)
        return button_list

    def add_list_to_column(self, col):
        listbox = qtw.QListWidget(self)
        listbox.setSelectionMode(qtw.QAbstractItemView.SelectionMode.ExtendedSelection)
        col.addWidget(listbox)
        return listbox

    def add_grid_to_line(self, hbox):
        gbox = qtw.QGridLayout()
        hbox.addLayout(gbox)
        return gbox

    def add_checkbox_to_grid(self, gbox, row, col, caption):
        checkbox = qtw.QCheckBox(caption, self)
        gbox.addWidget(checkbox, row, col)
        return checkbox

    def add_spinbox_to_grid(self, gbox, row, col, start, step, text_before, text_after):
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
        sys.exit(self.app.exec())

    def set_waiting_cursor(self):
        self.app.setOverrideCursor(gui.QCursor(core.Qt.CursorShape.WaitCursor))

    def unset_waiting_cursor(self):
        self.app.restoreOverrideCursor()

    def set_focus_to(self, widget):
        """Move focus to a field on the screen
        """
        widget.setFocus()

    def clear_listbox(self, lb):
        """clear the listboxes (on change of filename)
        """
        lb.clear()

    def populate_listbox(self, lb, values):
        """fill the listboxes with values (after loading a module)
        """
        lb.addItems(values)

    def get_selector_text(self, cb):
        return cb.currentText()

    def set_selector_text(self, cb, text):
        cb.setEditText(text)

    def add_item_to_selector(self, cb, item):
        cb.addItem(item)

    def get_filename_to_open(self, caption, default, filtertext):
        return qtw.QFileDialog.getOpenFileName(self, caption, default, filtertext)[0]

    def show_message(self, caption, message):
        qtw.QMessageBox.information(self, caption, message)

    def set_textfield_value(self, textfield, text):
        textfield.setText(text)

    def activate_left(self):
        """move focus to the listbox on the left
        """
        item = self.list_samples.currentItem()
        if not item:
            item = self.list_samples.item(0)
        if item:
            self.list_samples.setCurrentItem(item)
            item.setSelected(True)
        self.list_samples.setFocus(True)

    def get_list_selected_item(self, lb):
        item = lb.currentItem()
        if not item:
            item = lb.item(0)

    def get_list_itemcount(self, lb):
        return len(lb)

    def set_list_selected_item(self, lb, item):
        lb.setCurrentItem(item)
        item.setSelected(True)

    def get_list_selection(self, lb):
        return lb.selectedItems()

    def get_selected_rowindex(self, lb, item):
        return lb.row(item)

    def remove_from_list_by_item(self, lb, item):
        return lb.takeItem(lb.row(item))

    def remove_from_list_by_index(self, lb, index):
        return lb.takeItem(index)

    def insert_listitem(self, lb, item, index):
        lb.insertItem(index, item)

    def select_item(self, lb, item):
        item.setSelected(True)

    def ensure_item_visible(self, lb, item):
        lb.scrollToItem(item)

    def clear_list_selection(self, lb):
        lb.clearSelection()

    def get_listitem_text(self, lb, item):
        return item.text()

    def set_listitem_text(self, lb, item, text):
        item.setText(text)

    def get_text_from_user(self, caption, prompt, text):
        return qtw.QInputDialog.getText(self, caption, prompt, text)

    def get_dest_dialog(self, dirname):
        """callback for button to change standard output location
        """
        if GetDestDialog(self, text=dirname).exec() == qtw.QDialog.DialogCode.Accepted:
            return self.newdir
        return ''

    def create_dummy_sampleitem(self, text):
        new = qtw.QListWidgetItem(text)
        self.mark_samples.addItem(new)
        self.mark_samples.scrollToItem(new)
        self.mark_samples.currentItem().setSelected(False)
        return new

    def unselect_selected_listitems(self, lb):
        for item in lb.selectedItems():
            item.setSelected(False)

    def enable_field(self, widget, value):
        widget.setEnabled(value)

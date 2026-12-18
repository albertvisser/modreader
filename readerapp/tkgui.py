"""
ModReader - code to realize the gui part using Tkinter
"""
import os.path
import functools
# import datetime
# import contextlib
import tkinter as tk
from tkinter import ttk
import tkinter.filedialog as tkFileDialog
import tkinter.messagebox as tkMessageBox
# import modreader


class ReaderGui(ttk.Frame):
    """Main screen for the application
    """
    def __init__(self, app, title):
        self.app = app
        self.root = tk.Tk()
        self.root.title(title)
        # super().__init__(root)
        # self.pack()
        self.frm = ttk.Frame(self.root)
        self.frm.pack(fill="both", expand=True, side="top")
        self.textvars = {}

    def start_screen_line(self, margin=0, first=False):
        "start a new line on the screen and return a reference to it"
        # bij margin padx en pady gebruiken?
        if first:
            ttk.Frame(self.frm).pack(side=tk.TOP, pady=5)
        frm = ttk.Frame(self.frm)
        ttk.Label(frm, text="").pack(side=tk.LEFT)
        return frm

    def end_screen_line(self, frm, margin=0, last=False):
        "finish the line and add it to the screen container"
        ttk.Label(frm, text="").pack(side=tk.RIGHT)
        frm.pack(side=tk.TOP)
        if last:
            ttk.Frame(self.frm).pack(side=tk.BOTTOM, pady=5)

    def add_selector_to_line(self, frm, caption, items, callback):
        "add a title and a selection box to a screen line and return a reference to the selector"
        ttk.Label(frm, text=caption, width=17).pack(side=tk.LEFT)
        var = tk.StringVar()
        select = ttk.Combobox(frm, width=60, values=items, textvariable=var)
        self.textvars[select] = var
        select.set(items[0])
        select.pack(side=tk.LEFT, padx=5, pady=5)
        return select

    def add_button_to_line(self, frm, caption, callback):
        "add a button to a screen line"
        pos, text, char = get_shortcut_info(caption)
        button = ttk.Button(frm, text=text, command=callback, underline=pos)
        button.pack(side=tk.LEFT, padx=5)
        button.bind('<Return>', callback)
        self.root.bind_all(f'<Alt-{char}>', callback)

    def add_text_to_line(self, frm, caption):
        "add some fixed text to a screen line and return a reference to it"
        ttk.Label(frm, text=caption).pack(side=tk.LEFT)

    def add_textfield_to_line(self, frm, value):
        "add a field for text input to a screen line and return a reference to it"
        var = tk.StringVar()
        var.set(value)
        entry = ttk.Entry(frm, width=40, textvariable=var)
        self.textvars[entry] = var
        entry.pack(side=tk.LEFT)
        return entry

    def start_column(self, frm, margin=0):
        "add a vertical container and return a reference to it"
        col = ttk.Frame(frm)
        return col

    def end_column(self, col, frm, margin=0):
        "end a vertical container"
        col.pack(expand=True, side=tk.LEFT, padx=10)

    def add_text_to_column(self, col, caption):
        "add some fixed text to a screen column"
        ttk.Label(col, text=caption).pack(side=tk.TOP)
        # frm = tk.Frame(self)
        # frm.pack(fill="both", expand=True, side="top")
        # tk.Label(frm, text="Mark Drum Samples:", width=17).pack(side="left")

    def add_buttons_to_column(self, col, buttondefs):
        "add some buttons to a column and return a list containing references to them"
        button_list = []
        for caption, callback in buttondefs:
            pos, text, char = get_shortcut_info(caption)
            if pos:
                button = ttk.Button(col, text=text, command=callback, underline=pos)
            else:
                button = ttk.Button(col, text=text, command=callback)
            button.pack()
            button.bind('<Return>', callback)
            if char:
                self.root.bind_all(f'<Alt-{char}>', callback)
            button_list.append(button)
        return button_list

    def add_list_to_column(self, col):
        "add a listbox to a column and return a reference to it"
        listbox = tk.Listbox(col, width=32, selectmode=tk.EXTENDED, exportselection=False)
        listbox.pack(side="left")
        return listbox

    def add_grid_to_line(self, frm):
        "add a grid container to a screen line and return a reference to it"
        gbox = ttk.Frame(frm)
        gbox.pack(side=tk.LEFT, fill=tk.BOTH)
        return gbox

    def add_checkbox_to_grid(self, gbox, row, col, caption):
        "add a checkbox to a grid and return a reference to it"
        var = tk.IntVar()
        var.set(0)
        checkbox = ttk.Checkbutton(gbox, text=caption, variable=var)
        # side_to_pack = tk.TOP if col == 0 else tk.LEFT
        checkbox.grid(row=row, column=col, sticky=tk.W, padx=10)
        # checkbox.pack(side=side_to_pack)
        self.textvars[checkbox] = var
        return checkbox

    def add_spinbox_to_grid(self, gbox, row, col, start, step, text_before, text_after):
        "add a spinbox with preceding and following text it to a grid and return a reference to it"
        var = tk.IntVar()
        # var.set(0)
        hbox = ttk.Frame(gbox)
        ttk.Label(hbox, text=text_before).pack(side=tk.LEFT)
        spinner = tk.Spinbox(hbox, width=2, from_=start, to=start + step * 5, increment=step,
                             textvariable=var)
        self.textvars[spinner] = var
        spinner.pack(side=tk.LEFT)
        ttk.Label(hbox, text=text_after).pack(side=tk.LEFT)
        # side_to_pack = tk.TOP if col == 0 else tk.LEFT
        # hbox.pack(side=side_to_pack)
        hbox.grid(row=row, column=col, sticky=tk.W, padx=10)
        return spinner

    def finalize_screen(self, focusfield):
        "add the screen container to the app, set focus to the given field and show the screen"
        focusfield.focus_set()

    def create_action(self, name, shortcut, callback):
        """assign actions to keystroke combinations
        """
        parts = shortcut.replace('Ctrl', 'Control').split('+')
        if len(parts[-1]) == 1:
            parts[-1] = parts[-1].lower()
        elif parts[-1] == 'Del':
            parts[-1] = 'Delete'
        self.root.bind_all(f"<{'-'.join(parts)}>", callback)
        if parts[-1] in ('Right', 'Left', 'Up', 'Down'):
            parts[-1] = 'KP_' + parts[-1]
            self.root.bind_all(f"<{'-'.join(parts)}>", callback)

    def go(self):
        "run the event loop until the user terminates it"
        self.root.mainloop()

    def set_waiting_cursor(self):
        "change the cursor to a busy cursor"
        self.root.configure(cursor="watch")

    def unset_waiting_cursor(self):
        "reset the busy cursor to its previous value"
        self.root.configure(cursor="arrow")

    def set_focus_to(self, widget):
        """Move focus to a field on the screen
        """
        widget.focus_set()

    def get_selector_text(self, cb):
        "return the selected item in a selction box"
        return self.textvars[cb].get()

    def set_selector_text(self, cb, text):
        "select an item in a selection box"
        self.textvars[cb].set(text)

    def add_item_to_selector(self, cb, item):
        "add a choice to a section box"
        cb.insert(item, 0)

    def get_filename_to_open(self, caption, default, filtertext):
        "ask for the namen of a(n existing) file"
        dir_, name = os.path.split(default)
        pad = tkFileDialog.askopenfilename(initialdir=dir_, initialfile=name)
        return pad

    def get_directory(self, caption, default):
        "ask for a directory"
        pad = tkFileDialog.askdirectory(title=caption, initialdir=default, mustexist=True)
        return pad

    def show_message(self, caption, message):
        "pop up a dialog with a message to the user"
        tkMessageBox.showinfo(caption, message)

    def set_textfield_value(self, textfield, text):
        "set the value for a text input field"
        self.textvars[textfield].set(text)

    def get_textfield_value(self, textfield):
        "return the value from a text input field"
        return self.textvars[textfield].get()

    def clear_listbox(self, lb):
        """clear out a listbox
        """
        lb.delete(0, "end")

    def populate_listbox(self, lb, values):
        """fill a listbox with series of values
        """
        for x in values:
            lb.insert("end", x)

    def get_list_itemcount(self, lb):
        "return the number of items in a list"
        return lb.size()

    def get_list_selected_item(self, lb):
        "return the focused item in a list"
        # ix = lb.curselection()[0]
        # return lb.get(ix)
        return lb.get(tk.ACTIVE)

    def set_list_selected_item(self, lb, item):
        "mark the given listbox item as selected"
        for ix in range(lb.size()):
            if lb.get(ix) == item:
                lb.selection_set(ix)
                break
        # lb.activate(ix) # dit is geen toevoegen aan de selectie, meer vergelijkbaar met current

    def get_list_selection(self, lb):
        "return the selected items for a given listbox"
        return lb.curselection()

    def get_selected_rowindex(self, lb, item):
        "return the sequence number of an item in the list"
        if isinstance(item, int):
            ix = item
        else:
            for ix in range(lb.size()):
                if lb.get(ix) == item:
                    break
        return ix

    def remove_from_list_by_item(self, lb, item):
        "remove the item with a given text from a list"
        index = item
        item = lb.get(index)
        lb.delete(index)
        return item

    def remove_from_list_by_index(self, lb, index):
        "remove the nth item from a list"
        item = lb.get(index)
        lb.delete(index)
        return item

    def insert_listitem(self, lb, item, index=None):
        "insert an item into a list"
        index = tk.END if index is None else index
        lb.insert(index, item)

    def select_item(self, lb, item):
        "select a list item"
        for ix in range(lb.size()):
            if lb.get(ix) == item:
                lb.selection_set(ix)
                break

    def ensure_item_visible(self, lb, item):
        "make sure a list item can be seen"
        lb.see(item)   # NB: by index

    def clear_list_selection(self, lb):
        "clear the selection in a listbox"
        lb.selection_clear(0, tk.END)

    def get_listitem_text(self, lb, item):
        "return the text of a list item"
        if isinstance(item, int):
            return lb.get(item)
        return item

    def set_listitem_text(self, lb, item, text):
        "set the text for a list item"
        if isinstance(item, int):
            lb.delete(item)
            lb.insert(item, text)
        return text

    def get_list_itemtexts(self, lb):
        "return a list with the texts of all the items in a listbox"
        return [lb.get(ix) for ix in range(lb.size())]

    def get_text_from_user(self, caption, prompt, text):
        "pop up a dialog to ask for some text input"
        self.text = ''
        win = AskString(self, prompt, text)
        win.focus_set()
        win.grab_set()
        win.wait_window()
        return self.text

    def create_dummy_sampleitem(self, lb, text):
        "add a new list item, make it visible and select it"
        lb.insert(tk.END, text)
        lb.see(tk.END)
        lb.selection_clear(tk.END)
        return tk.END

    def unselect_selected_listitems(self, lb):
        "clear the selection in a listbox"
        for item in lb.curselection():
            lb.selection_clear(item)

    def enable_field(self, widget, value):
        "make a field available for input (or not)"
        # widget.configure(tk.NORMAL if value else tk.DISABLED)
        widget.state([f"{'!' if value else ''}disabled"])

    def get_checkbox_value(self, checkbox):
        "return the state of a checkbox"
        return bool(self.textvars[checkbox].get())

    def get_spinbox_value(self, spinbox):
        "return the value in a spinbox"
        return self.textvars[spinbox].get()

    def close(self):
        "end the applicationzc"
        self.root.destroy()

    def start_output_dialog(self):
        """create dialog to show output
        """
        dlg = tk.Toplevel(self.root)  # , width=1160, height=800)
        vbox = ttk.Frame(dlg, padding=10)
        vbox.grid(row=0, column=0, sticky=(tk.N, tk.E, tk.S, tk.W))
        dlg.nb = ttk.Notebook(vbox)
        dlg.nb.grid(row=0, column=0)
        hbox = ttk.Frame(vbox)
        hbox.grid(row=1, column=0)
        pos, text, char = get_shortcut_info('Done')
        callback = functools.partial(self.close_dialog, dlg)
        btn = ttk.Button(hbox, text=text, command=callback)
        dlg.bind_all('<Escape>', callback)
        dlg.bind_all('<Alt-Left>', functools.partial(self.prevpage, dlg.nb))
        dlg.bind_all('<Alt-KP_Left>', functools.partial(self.prevpage, dlg.nb))
        dlg.bind_all('<Alt-Right>', functools.partial(self.nextpage, dlg.nb))
        dlg.bind_all('<Alt-KP_Right>', functools.partial(self.nextpage, dlg.nb))
        btn.grid(row=0, column=0)
        return dlg

    def add_page_to_dialog(self, dlg, title):
        """create a page with a text field
        """
        pos = 0
        char = title[pos].lower()
        newpage = tk.Text(dlg.nb, font='TkFixedFont', width=144, height=50)
        dlg.nb.add(newpage, text=title, underline=pos, padding=4)
        # idx = dlg.nb.index(tk.END)
        dlg.bind_all(f'<Alt-{char}>', functools.partial(self.set_page, dlg.nb, newpage))  # idx))
        return newpage

    def add_text_to_page(self, page, contents):
        """enter the text for the page
        """
        page.insert(tk.END, '\n'.join(contents))
        # page['state'] = tk.DISABLED
        page.configure(state=tk.DISABLED)

    def send_dialog(self, dlg):
        """show and handle the dialog
        """
        dlg.focus_set()
        dlg.wait_visibility()
        dlg.grab_set()
        dlg.wait_window()

    def set_page(self, nb, page, *args):
        """react to keyboard shortcut to show page
        """
        nb.select(page)

    def nextpage(self, nb, *args):
        """react to keyboard shortcut to show page
        """
        current = nb.index(tk.CURRENT)
        last = nb.index(tk.END) - 1
        if current < last:
            nb.select(current + 1)
        else:
            nb.select(0)

    def prevpage(self, nb, *args):
        """react to keyboard shortcut to show page
        """
        current = nb.index(tk.CURRENT)
        last = nb.index(tk.END) - 1
        if current > 0:
            nb.select(current - 1)
        else:
            nb.select(last)

    def close_dialog(self, dlg, *args):
        """react to finish dialog from keyboard shortcut
        """
        dlg.destroy()


def get_shortcut_info(text):
    "extract shortcut indicators (location and mnemonic) from (button) text"
    pos, char = 0, ''
    if '&' in text:
        pos = text.index('&')
        text = text.replace('&', '')
        char = text[pos].lower()
    return pos, text, char


class AskString(tk.Toplevel):
    "Ask for text input"

    def __init__(self, parent, prompt, text):
        self.parent = parent
        super().__init__()
        frm = tk.Frame(self)
        frm.pack(fill="both", expand=True, side="top")
        tk.Label(frm, text=prompt).pack(side="top")
        self.text = tk.Entry(frm)
        self.text.pack(side="top")
        bbar = tk.Frame(frm)
        bbar.pack(fill="both", expand=True, side="top")
        tk.Label(bbar, text="").pack(side="left")
        ok_button = tk.Button(bbar, text="Ok", command=self.einde)
        ok_button.pack(side="left", padx=5, pady=5)
        ok_button.bind("<Return>", self.einde)
        ## self.bind("<Ctrl+Return>", self.einde)
        cancel_button = tk.Button(bbar, text="Cancel", command=self.destroy)
        cancel_button.pack(side="left", padx=5, pady=5)
        cancel_button.bind("<Return>", self.destroy)
        ## self.bind("<Escape>", self.destroy)
        tk.Label(bbar, text="").pack(side="left")

    def einde(self):
        "dialoog afsluiten bij akkoord"
        self.parent.text = self.text.get()
        self.destroy()

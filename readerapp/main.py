"""
modreadergui.py

original idea:
reads a given module,
shows the samples,
offers a screen where you can associate letters with drum samples,
creates a collection of files containing:
- the module name, samples list and patterns sequence
- the drumsamples together
- the other samples one-by-one
"""
import pathlib
import datetime
from . import gui
from . import shared, modreader, midreader, medreader, mmpreader, rppreader, xmreader

mru_filename = pathlib.Path(__file__).parent / 'mru_files'
MRU_MAX_ITEMS = 19
readers = {'mod': modreader.ModFile, 'mid': midreader.MidiFile, 'med': medreader.MedModule,
           'mmpz': mmpreader.MMPFile, 'rpp': rppreader.RppFile, 'xm': xmreader.ExtModule}


def waiting_cursor(func, *args, **kwargs):
    "change the cursor before and after an operation"
    def wrap_operation(self):
        "the wrapped operation is a method without arguments"
        self.gui.set_waiting_cursor()
        func(self, *args, **kwargs)
        self.gui.unset_waiting_cursor()
    return wrap_operation


class Reader:
    """Main screen for the application
    """
    def __init__(self):
        self.loaded = None
        self.drums = []
        self.nondrums = []
        self.filenaam = ''
        self.title = "ModReaderGui"
        self.gui = gui.ReaderGui(self, self.title)
        try:
            self._mru_items = mru_filename.read_text().strip().split('\n')
        except FileNotFoundError:
            self._mru_items = []
        self.create_screen()
        self.create_shortcuts()
        self.newdir = str(shared.basedir)

    def create_screen(self):
        "build the user interface"
        line = self.gui.start_screen_line(first=True)
        self.ask_modfile = self.gui.add_selector_to_line(line, 'Select module file:',
                                                         self._mru_items, self.namechange)
        self.gui.add_button_to_line(line, '&Browse', self.find_file)
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        self.gui.add_button_to_line(line, '&Load module', self.load_module)
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        self.gui.add_text_to_line(line, "Select + Move drum samples:")
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        col = self.gui.start_column(line, 9)
        self.gui.add_text_to_column(col, "Reorder\nremaining\ninstruments:")
        self.gui.add_buttons_to_column(col, ([('Move U&p', self.move_inst_up),
                                              ('Move D&own', self.move_inst_down)]))
        self.gui.end_column(col, line)
        col = self.gui.start_column(line, None)
        self.list_samples = self.gui.add_list_to_column(col)
        self.gui.end_column(col, line, None)
        col = self.gui.start_column(line)
        self.gui.add_buttons_to_column(col, ([('→', self.move_to_right),
                                              ('←', self.move_to_left)]))
        self.gui.end_column(col, line)
        col = self.gui.start_column(line, None)
        self.mark_samples = self.gui.add_list_to_column(col)
        self.gui.end_column(col, line, None)
        col = self.gui.start_column(line, 9)
        self.gui.add_text_to_column(col, "Reorder\ndrum samples:")
        self.remove_button = self.gui.add_buttons_to_column(col, ([('Move &Up', self.move_drum_up),
                                                                   ('Move &Down',
                                                                    self.move_drum_down),
                                                                   ('&Assign letter', self.assign),
                                                                   ('&Remove', self.remove)]))[-1]
        self.gui.enable_field(self.remove_button, False)
        self.gui.end_column(col, line)
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        self.gui.add_text_to_line(line, "Destination directory:")
        # self.dest = self.gui.add_text_to_line(line, str(shared.basedir))
        self.dest = self.gui.add_textfield_to_line(line, str(shared.basedir))
        self.gui.add_button_to_line(line, "Cha&nge", self.change_dest)
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        grid = self.gui.add_grid_to_line(line)
        self.check_full = self.gui.add_checkbox_to_grid(grid, 0, 0, 'Show as continual timeline')
        self.max_events = self.gui.add_spinbox_to_grid(grid, 0, 1, 32, 8,
                                                       'Break up in max.', 'events ')
        self.check_nonempty = self.gui.add_checkbox_to_grid(grid, 0, 2, "Crop empty tracks")
        self.check_align = self.gui.add_checkbox_to_grid(grid, 1, 1,
                                                         "Align drumtracks with instruments")
        self.check_allinone = self.gui.add_checkbox_to_grid(grid, 1, 2, "All in one file")
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        self.gui.add_button_to_line(line, "&Create transcription files", self.create_files)
        self.gui.add_button_to_line(line, "&Output to screen", self.show_output)
        self.gui.add_button_to_line(line, "E&xit", self.exit)
        self.gui.end_screen_line(line, last=True)
        self.gui.finalize_screen(self.ask_modfile)

    def create_shortcuts(self):
        """assign actions to keystroke combinations
        """
        self.helpitems = ['Use Alt with the underscored letters or']
        self.actionlist = (
            ('Activate filename field', 'Ctrl+Home', self.activate_filename),
            ('Select a file', 'Ctrl+F', self.find_file),
            ('Load indicated module', 'Ctrl+O', self.load_module),
            ('Activate left listbox', 'Ctrl+L', self.activate_left),
            ('Move sample to right listbox', 'Ctrl+Right', self.move_to_right),
            ('Activate right listbox', 'Ctrl+R', self.activate_right),
            ('Move sample to left listbox', 'Ctrl+Left', self.move_to_left),
            ('Move sample up in left list', 'Ctrl+Up', self.move_inst_up),
            ('Move sample down in left list', 'Ctrl+Down', self.move_inst_down),
            ('Move sample up in right list', 'Ctrl+Shift+Up', self.move_drum_up),
            ('Move sample down in right list', 'Ctrl+Shift+Down', self.move_drum_down),
            ('Assign letter(s) to sample', 'F2', self.assign),
            ('Delete dummy sample', 'Del', self.remove),
            ('Focus transcription options', 'Ctrl+T', self.options),
            ('Create transcription files', 'Ctrl+G', self.create_files),
            ('Output to screen', 'Ctrl+S', self.show_output),
            ('Quit the application', 'Ctrl+Q', self.exit),
            ('Show this screen', 'F1', self.help))

        for name, shortcut, callback in self.actionlist:
            self.gui.create_action(name, shortcut, callback)
            fmt = '\t\t'
            if shortcut in ('Ctrl+Shift+Up', 'Ctrl+Shift+Down'):
                fmt = '\t'
            self.helpitems.append(f'{shortcut}{fmt}{name}')

    def run(self):
        "send the screen and handle all the events"
        self.gui.go()

    def activate_filename(self, *args):
        """Move focus to the filename field
        """
        self.gui.set_focus_to(self.ask_modfile)

    def namechange(self):
        """clear the listboxes (on change of filename)
        """
        self.gui.clear_listbox(self.list_samples)
        self.gui.clear_listbox(self.mark_samples)

    def find_file(self, *args):
        """event handler voor 'zoek in directory'"""
        oupad = self.gui.get_selector_text(self.ask_modfile) or str(shared.location)
        file_filter = ' '.join([f'*.{x}' for x in shared.known_files])
        name = self.gui.get_filename_to_open("Open File", oupad, f"Known files ({file_filter})")
        if name not in ("", oupad):
            self.gui.set_selector_text(self.ask_modfile, name)
            if name not in self._mru_items:
                self._mru_items.insert(0, name)
                if len(self._mru_items) > MRU_MAX_ITEMS:
                    self._mru_items.pop()
                self.gui.add_item_to_selector(self.ask_modfile, name)

    def load_module(self, *args):
        """load and parse the chosen file and show detected instruments
        """
        # decorator is hier niet handig
        # omdat ik de wait cursor pas na de input controle aangezet wil hebben
        pad = self.gui.get_selector_text(self.ask_modfile)
        fn = pathlib.Path(pad)
        self.ftype = fn.suffix[1:].lower()
        msg = ''
        if not pad:
            msg = 'You need to provide a filename'
        elif not fn.exists():
            msg = 'File does not exist'
        elif self.ftype not in shared.known_files:
            msg = 'Unknown extension for module'
        if msg:
            self.gui.show_message(self.title, msg)
            return
        self.gui.set_waiting_cursor()
        try:
            self.loaded = readers[self.ftype](pad)
        except FileNotFoundError as e:
            self.gui.unset_waiting_cursor()
            if "'midicsv'" in str(e):
                msg = "Can't read midi files. Please install the Python package 'midicsv'"
            elif "'lmms'" in str(e):
                msg = "Can't read packed LMMS files. Please install the LMMS program"
            else:
                raise
        if msg:
            self.gui.show_message(self.title, msg)
            return
        self.nondrums = self.loaded.nondrums
        self.drums = self.loaded.drums
        self.gui.clear_listbox(self.list_samples)
        self.gui.populate_listbox(self.list_samples, self.nondrums)
        self.gui.clear_listbox(self.mark_samples)
        self.usedtohave = {}
        if self.drums:
            self.gui.populate_listbox(self.mark_samples, self.drums)
        self.newdir = str(shared.basedir / pathlib.Path(pad).with_suffix('').name.replace('_', '-'))
        self.gui.set_textfield_value(self.dest, self.newdir)
        self.gui.unset_waiting_cursor()

    def activate_left(self, *args):
        """move focus to the listbox on the left
        """
        # item = self.gui.get_list_selected_item(self.list_samples)
        # if item:
        #     self.gui.set_list_selected_item(self.list_samples, item)
        self.gui.set_focus_to(self.list_samples)

    def activate_right(self, *args):
        """move focus to the listbox on the right
        """
        # item = self.gui.get_list_selected_item(self.mark_samples)
        # if item:
        #     self.gui.set_list_selected_item(self.mark_samples, item)
        self.gui.set_focus_to(self.mark_samples)

    def check_selected(self, lst, only_one=False, for_now=False):
        """check if any items (instruments) were selected
        """
        selected = self.gui.get_list_selection(lst)
        msg = ''
        if len(selected) == 0:
            if only_one and not for_now:
                msg = 'Please select an instrument'
            else:
                msg = 'Please select one or more instruments'
        if not msg and len(selected) > 1 and only_one:
            msg = 'One at a time, please'
            if for_now:
                msg += ' (for now)'
        if msg:
            self.gui.show_message(self.title, msg)
            return []
        return selected

    def move_to_right(self, *args):
        """overbrengen naar rechterlijst zodat alleen de niet-drums overblijven
        """
        selected = self.check_selected(self.list_samples)
        if not selected:
            return
        self.move_sideways(selected, self.list_samples, self.mark_samples)

    def move_to_left(self, *args):
        """overbrengen naar linkerlijst (om alleen drumsamples over te houden)
        """
        selected = self.check_selected(self.mark_samples)
        if not selected:
            return
        self.move_sideways(selected, self.mark_samples, self.list_samples)

    def move_sideways(self, selected, fromlist, tolist):
        """verplaats item van de ene lijst naar de andere
        """
        # meegeven van fromlist aan get/set_listitemtext kan strikt genomen niet, maar de methodes
        # zijn zo gemaakt dat ze bij meegeven van een tekst het listbox argument niet gebruiken
        templist = []
        for item in reversed(selected):
            # templist.insert(0, self.gui.remove_from_list_by_item(fromlist, item))
            listitem = self.gui.remove_from_list_by_item(fromlist, item)
            test = self.gui.get_listitem_text(fromlist, listitem)
            if fromlist == self.list_samples:
                try:
                    letter = self.usedtohave[test]
                except KeyError:
                    samps = [x.strip().lower() for x in test.split('+')]
                    letter = ''
                    for x in samps:
                        try:
                            letter += shared.samp2other[x]
                        except KeyError:
                            letter += x[0]
                listitem = self.gui.set_listitem_text(fromlist, listitem, f'{test} ({letter})')
            else:
                x, y = test.rsplit(' (', 1)
                listitem = self.gui.set_listitem_text(fromlist, listitem, x)
                self.usedtohave[x] = y[:-1]
            templist.insert(0, listitem)
        self.gui.clear_list_selection(tolist)
        for item in templist:
            # test = self.gui.get_listitem_text(tolist, item)
            # if fromlist == self.list_samples:
            #     try:
            #         letter = self.usedtohave[test]
            #     except KeyError:
            #         samps = [x.strip().lower() for x in test.split('+')]
            #         letter = ''
            #         for x in samps:
            #             try:
            #                 letter += shared.samp2other[x]
            #             except KeyError:
            #                 letter += x[0]
            #     self.gui.set_listitem_text(tolist, item, f'{test} ({letter})')
            # else:
            #     x, y = test.rsplit(' (', 1)
            #     self.gui.set_listitem_text(tolist, item, x)
            #     self.usedtohave[x] = y[:-1]
            # self.gui.add_item_to_selector(tolist, item)
            self.gui.insert_listitem(tolist, item)
            self.gui.set_list_selected_item(tolist, item)
        self.gui.set_focus_to(tolist)

    def move_drum_up(self, *args):
        """entry verplaatsen voor realiseren juiste volgorde
        """
        selected = self.check_selected(self.mark_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_up(self.mark_samples, selected)

    def move_drum_down(self, *args):
        """entry verplaatsen voor realiseren juiste volgorde
        """
        selected = self.check_selected(self.mark_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_down(self.mark_samples, selected)

    def move_inst_up(self, *args):
        """entry verplaatsen voor realiseren juiste volgorde
        """
        selected = self.check_selected(self.list_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_up(self.list_samples, selected)

    def move_inst_down(self, *args):
        """entry verplaatsen voor realiseren juiste volgordSelectionModee
        """
        selected = self.check_selected(self.list_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_down(self.list_samples, selected)

    def move_up(self, listbox, selected):
        "move an item up in a list"
        selindx = self.gui.get_selected_rowindex(listbox, selected[0])
        if selindx > 0:
            item = self.gui.remove_from_list_by_index(listbox, selindx)
            self.gui.insert_listitem(listbox, item, selindx - 1)
            self.gui.select_item(listbox, item)
            self.gui.ensure_item_visible(listbox, selindx)

    def move_down(self, listbox, selected):
        "move an item down in a list"
        selindx = self.gui.get_selected_rowindex(listbox, selected[0])
        if selindx < self.gui.get_list_itemcount(listbox) - 1:
            item = self.gui.remove_from_list_by_index(listbox, selindx)
            self.gui.insert_listitem(listbox, item, selindx + 1)
            self.gui.select_item(listbox, item)
            self.gui.ensure_item_visible(listbox, selindx)

    def assign(self, *args):
        """letter toekennen voor in display
        """
        selected = self.check_selected(self.mark_samples, only_one=True)
        if not selected:
            return
        try:
            inst, data = self.gui.get_listitem_text(self.mark_samples, selected[0]).rsplit(None, 1)
        except ValueError:
            inst, data = self.gui.get_listitem_text(self.mark_samples, selected[0]), ''
        text = self.gui.get_text_from_user(self.title,
                                           f'Enter letter(s) to be printed for "{inst}"\n'
                                           '("*" for a midi drumtrack)', text=data[1:-1])
        if text:
            inst += f" ({text})"
            self.gui.set_listitem_text(self.mark_samples, selected[0], inst)

    def remove(self, *args):
        """delete superfluous item from the drum instruments list
        """
        # selected = self.mark_samples.selectedItems()
        selected = self.check_selected(self.mark_samples)
        for item in selected:
            if not self.gui.get_listitem_text(self.mark_samples, item).startswith('dummy_sample ('):
                self.gui.show_message(self.title, 'You can only remove dummy samples')
                return
        for item in selected:
            self.gui.remove_from_list_by_item(self.mark_samples, item)

    def change_dest(self, *args):
        """callback for button to change standard output location
        """
        newvalue = self.gui.get_directory("Select Directory", self.newdir)
        if newvalue:
            self.newdir = newvalue
            self.gui.set_textfield_value(self.dest, self.newdir)

    def options(self, *args):
        """Move focus to the first button on the "options" line
        """
        self.gui.set_focus_to(self.check_full)

    def show_output(self, *args):
        """output to screen
        """
        msg = ''
        if not self.loaded:
            msg = 'Please load a module first'
        if not msg:
            msg = self.check_letter_assignments()
        if not msg:
            data, errors = self.do_creation(to_screen=True)
            msg = '\n'.join(errors)
        if msg:
            self.gui.show_message(self.title, msg)
            return
        dialog = self.gui.start_output_dialog()
        for pagenum, item in enumerate(data):
            page = self.gui.add_page_to_dialog(dialog, item[0])
            self.gui.add_text_to_page(page, item[1])
        self.gui.send_dialog(dialog)

    def create_files(self, *args):
        """produce output and notify when ready
        """
        msg = ''
        if not self.loaded:
            msg = 'Please load a module first'
        if not msg:
            msg = self.check_letter_assignments()
        if not msg:
            pathlib.Path(self.newdir).mkdir(exist_ok=True, parents=True)
            errors = self.do_creation()[1]
            msg = '\n'.join(errors) or 'Done'
        self.gui.show_message(self.title, msg)

    def help(self, *args):
        """show some help info
        """
        self.gui.show_message('Keyboard Shortcuts', '\n'.join(self.helpitems))

    def exit(self, *args):
        """close the application
        """
        mru_filename.write_text('\n'.join(self._mru_items) + '\n')
        self.gui.close()

    def check_letter_assignments(self):
        """Check if all drum instruments are assigned a letter
        """
        msg = ''
        samples, letters, printseq = [], [], ''

        # get all letters assigned to sample
        all_item_texts = self.gui.get_list_itemtexts(self.mark_samples)
        try:
            for x, y in [z.rsplit(None, 1) for z in all_item_texts]:
                samples.append(x)
                letters.append(y[1:-1])
        except ValueError:
            msg = 'Please assign letters to *all* drumtracks'

        if not msg:
            printseq = "".join([x for x in letters if len(x) == 1])
            test_printseq = printseq.replace('*', '')
            if len(test_printseq) != len(set(test_printseq)):
                msg = 'Please correct multiple assignments to the same letter'

        if not msg:
            ready = True
            first = True
            for x in sorted(set(''.join(list(letters)))):
                if x not in printseq:
                    new = self.gui.create_dummy_sampleitem(self.mark_samples, f'dummy_sample ({x})')
                    if first:
                        first = False
                        self.gui.unselect_selected_listitems(self.mark_samples)
                        # for item in self.mark_samples.selectedItems():
                            # item.setSelected(False)
                        # FIXME: kan dit ook met self.mark_samples.clear_selection ?
                    self.gui.select_item(self.mark_samples, new)
                    self.gui.enable_field(self.remove_button, True)
                    ready = False
            if not ready:
                msg = ('Do not forget to also reorder the dummy sample(s)'
                       ' so their letters are in the right position')
        self.assigned = samples, letters, printseq
        return msg

    def get_general_filename(self):
        """determine filename for overview file
        """
        return self.get_instrument_filename('general')

    def get_drums_filename(self):
        """determine filename for drum instrument file
        """
        return self.get_instrument_filename('drums')

    def get_instrument_filename(self, name):
        """determine filename for "regular" instrument file
        """
        root = pathlib.Path(self.gui.get_textfield_value(self.dest))
        return str(root / f'{self.dts}-{self.ftype}-{name}')

    def list_items(self, listbox):
        """retrieve list of items listed in listbox
        """
        return self.gui.get_list_itemtexts(listbox)

    # @waiting_cursor
    def do_creation(self, *args, to_screen=False):
        """create output file(s)
        """
        self.gui.set_waiting_cursor()
        self.dts = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        options = {'short_format': not self.gui.get_checkbox_value(self.check_align),
                   'continuous': self.gui.get_checkbox_value(self.check_full),
                   'max_events': self.gui.get_spinbox_value(self.max_events),
                   'crop_empty': self.gui.get_checkbox_value(self.check_nonempty),
                   'single_file': self.gui.get_checkbox_value(self.check_allinone),
                   'to_screen': to_screen}
        data = self.loaded.process(self, options)
        self.gui.unset_waiting_cursor()
        return data

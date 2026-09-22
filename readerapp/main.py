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
from . import qtgui as gui
from . import shared, modreader, midreader, medreader, mmpreader, rppreader, xmreader

mru_filename = pathlib.Path(__file__).parent / 'mru_files'


def waiting_cursor(func):
    "change the cursor before and after an operation"
    def wrap_operation(self):
        "the wrapped operation is a method without arguments"
        self.gui.set_waiting_cursor()
        func(self)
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
        line = self.gui.start_screen_line()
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
        col = self.gui.start_column(9)
        self.gui.add_text_to_column(col, "Reorder\nremaining\ninstruments:")
        self.gui.add_buttons_to_column(col, ([('Move U&p', self.move_inst_up),
                                              ('Move D&own', self.move_inst_down)]))
        self.gui.end_column(col, line)
        col = self.gui.start_column(None)
        self.list_samples = self.gui.add_list_to_column(col)
        self.gui.end_column(col, line, None)
        col = self.gui.start_column()
        self.gui.add_buttons_to_column(col, ([('→', self.move_to_right),
                                              ('←', self.move_to_left)]))
        self.gui.end_column(col, line)
        col = self.gui.start_column(None)
        self.mark_samples = self.gui.add_list_to_column(col)
        self.gui.end_column(col, line, None)
        col = self.gui.start_column(9)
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
        self.dest = self.gui.add_text_to_line(line, str(shared.basedir))
        self.gui.add_button_to_line(line, "Cha&nge", self.change_dest)
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        grid = self.gui.add_grid_to_line(line)
        self.check_full = self.gui.add_checkbox_to_grid(grid, 0, 0, 'Show as continual &timeline:')
        self.max_events = self.gui.add_spinbox_to_grid(grid, 0, 1, 32, 8,
                                                       'Break up in max.', 'events ')
        self.check_nonempty = self.gui.add_checkbox_to_grid(grid, 0, 2, "Crop empty tracks")
        self.check_align = self.gui.add_checkbox_to_grid(grid, 1, 1,
                                                         "Align drumtracks with instruments")
        self.check_allinone = self.gui.add_checkbox_to_grid(grid, 1, 2, "All in one file")
        self.gui.end_screen_line(line)
        line = self.gui.start_screen_line()
        self.gui.add_button_to_line(line, "&Create transcription files", self.create_files)
        self.gui.add_button_to_line(line, "E&xit", self.gui.close)
        self.gui.end_screen_line(line)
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
            ('Create transcription files', 'Ctrl+S', self.create_files),
            ('Quit the application', 'Ctrl+Q', self.exit),
            ('Show this screen', 'F1', self.help))

        for name, shortcut, callback in self.actionlist:
            self.gui.create_action(name, shortcut, callback)
            fmt = '\t\t'
            if shortcut in ['Ctrl+Shift+Down']:
                fmt = '\t'
            self.helpitems.append(f'{shortcut}{fmt}{name}')

    def run(self):
        self.gui.go()

    def activate_filename(self):
        """Move focus to the filename field
        """
        self.gui.set_focus_to(self.ask_modfile)

    def namechange(self):
        """clear the listboxes (on change of filename)
        """
        self.gui.clear_listbox(self.list_samples)
        self.gui.clear_listbox(self.mark_samples)

    def find_file(self):
        """event handler voor 'zoek in directory'"""
        oupad = self.gui.get_selector_text(self.ask_modfile) or str(shared.location)
        file_filter = ' '.join([f'*.{x}' for x in shared.known_files])
        name = self.gui.get_filename_to_open("Open File", oupad, f"Known files ({file_filter})")
        if name not in ("", oupad):
            self.gui.set_selector_text(self.ask_modfile)
            if name not in self._mru_items:
                self._mru_items.append(name)
                max_items = 9
                if len(self._mru_items) > max_items:
                    self._mru_items.pop(0)
                self.add_item_to_selector(self.ask_modfile, name)

    @waiting_cursor
    def load_module(self):
        """load and parse the chosen file and show detected instruments
        """
        pad = self.gui.get_selector_text(self.ask_modfile)
        fn = pathlib.Path(pad)
        msg = ''
        if not pad:
            msg = 'You need to provide a filename'
        elif not fn.exists():
            msg = 'File does not exist'
        if msg:
            self.gui.show_message(self.title, msg)
            return
        self.ftype = fn.suffix[1:].lower()
        if self.ftype == 'mod':
            self.loaded = modreader.ModFile(pad)
            self.nondrums = [x[0] for x in self.loaded.samples.values() if x[0]]
            self.drums = []
        elif self.ftype == 'mid':
            drumchnl = 10
            self.loaded = midreader.MidiFile(pad)
            self.nondrums = [x[0] for x in self.loaded.instruments.values() if x[1] != drumchnl]
            self.drums = [x[0] + " (*)" for x in self.loaded.instruments.values() if x[1] == drumchnl]
        elif self.ftype == 'med':
            self.loaded = medreader.MedModule(pad)
            self.nondrums = [x[1] for x in self.loaded.samplenames]
            self.drums = []
        elif self.ftype == 'mmpz':
            self.loaded = mmpreader.MMPFile(pad)
            self.nondrums = self.loaded.tracknames
            if self.loaded.bbtracknames:
                self.drums = [f'{x} ({x[0]})' for x in self.loaded.bbtracknames]
            else:
                self.drums = []
        elif self.ftype == 'rpp':
            self.loaded = rppreader.RppFile(pad)
            self.nondrums = [y for x, y in self.loaded.instruments.items()
                             if not self.loaded.patterns[x][0][1]['drumtrack']]
            self.drums = [y + ' (*)' for x, y in self.loaded.instruments.items()
                          if self.loaded.patterns[x][0][1]['drumtrack']]
        elif self.ftype == 'xm':
            self.loaded = xmreader.ExtModule(pad)
            self.nondrums = [x[1] for x in self.loaded.samplenames]
            self.drums = []
        self.gui.clear_listbox(self.list_samples)
        self.gui.populate_listbox(self.list_samples, self.nondrums)
        self.gui.clear_listbox(self.mark_samples)
        self.usedtohave = {}
        if self.drums:
            self.mark_samples.addItems(self.drums)
        self.newdir = str(shared.basedir / pathlib.Path(pad).with_suffix('').name.replace('_', '-'))
        self.gui.set_textfield_value(self.dest, self.newdir)

    def activate_left(self):
        """move focus to the listbox on the left
        """
        item = self.gui.get_list_selected_item(self.list_samples)
        if item:
            self.gui.set_list_selected_item(list_samples, item)
        self.gui.set_focus_to(self.list_samples)

    def activate_right(self):
        """move focus to the listbox on the right
        """
        item = self.gui.get_list_selected_item(self.mark_samples)
        if item:
            self.gui.set_list_selected_item(mark_samples, item)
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

    def move_to_right(self):
        """overbrengen naar rechterlijst zodat alleen de niet-drums overblijven
        """
        selected = self.check_selected(self.list_samples)
        if not selected:
            return
        self.move_sideways(selected, self.list_samples, self.mark_samples)

    def move_to_left(self):
        """overbrengen naar linkerlijst (om alleen drumsamples over te houden)
        """
        selected = self.check_selected(self.mark_samples)
        if not selected:
            return
        self.move_sideways(selected, self.mark_samples, self.list_samples)

    def move_sideways(self, selected, fromlist, tolist):
        """verplaats item van de ene lijst naar de andere
        """
        templist = []
        for item in reversed(selected):
            templist.insert(0, self.gui.remove_from_list_by_item(fromlist, item))
        self.gui.clear_list_selection(tolist)
        for item in templist:
            test = self.gui.get_listitem_text(tolist, item)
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
            self.gui.set_listitem_text(tolist, item, f'{test} ({letter})')
            self.gui.add_item_to_selector(tolist, item)
            self.gui.set_list_selected_item(tolist, item)
        self.gui.set_focus_to(tolist)

    def move_drum_up(self):
        """entry verplaatsen voor realiseren juiste volgorde
        """
        selected = self.check_selected(self.mark_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_up(self.mark_samples, selected, True)

    def move_drum_down(self):
        """entry verplaatsen voor realiseren juiste volgorde
        """
        selected = self.check_selected(self.mark_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_down(self.mark_samples, selected, False)

    def move_inst_up(self):
        """entry verplaatsen voor realiseren juiste volgorde
        """
        selected = self.check_selected(self.list_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_up(self.list_samples, selected, True)

    def move_inst_down(self):
        """entry verplaatsen voor realiseren juiste volgordSelectionModee
        """
        selected = self.check_selected(self.list_samples, only_one=True, for_now=True)
        if not selected:
            return
        self.move_down(self.list_samples, selected, False)

    def move_up(self, listbox, selected,  up):
        selindx = listbox.row(selected[0])
        if selindx > 0:
            item = self.gui.remove_from_list_by_index(listbox, selindx)
            self.gui.insert_listitem(listbox, item, selindx -1)
            self.gui.select_item(listbox, item)
            self.gui.ensure_item_visible(listbox, item)

    def move_down(self, listbox, selected,  up):
        selindx = listbox.row(selected[0])
        if selindx < self.gui.get_list_itemcount(listbox) - 1:
            item = self.gui.remove_from_list_by_index(listbox, selindx)
            self.gui.insert_listitem(listbox, item, selindx + 1)
            self.gui.select_item(listbox, item)
            self.gui.ensure_item_visible(listbox, item)

    def assign(self):
        """letter toekennen voor in display
        """
        selected = self.check_selected(self.mark_samples, only_one=True)
        if not selected:
            return
        try:
            inst, data = self.gui.get_listitem_text(selected[0]).rsplit(None, 1)
        except ValueError:
            inst, data = self.gui.get_listitem_text(selected[0]), ''
        text, ok_ = self.gui.get_text_from_user(self.title,
                                                f'Enter letter(s) to be printed for "{inst}"\n'
                                                '("*" for a midi drumtrack)', text=data[1:-1])
        if ok_:
            if text:
                inst += f" ({text})"
            self.gui.set_listitem_text(selected[0], inst)

    def remove(self):
        """delete superfluous item from the drum instruments list
        """
        selected = self.mark_samples.selectedItems()
        for item in selected:
            if not self.gui.get_listitem_text(item).startswith('dummy_sample ('):
                self.gui.show_message(self.title, 'You can only remove dummy samples')
                return
        for item in selected:
            self.gui.remove_from_list_by_item(self.mark_samples, item)

    def change_dest(self):
        """callback for button to change standard output location
        """
        if self.gui.get_dest_dialog(self.newdir):
            self.gui.set_textfield_value(self.dest, self.newdir)

    def options(self):
        """Move focus to the first button on the "options" line
        """
        self.gui.set_focus_to(self.check_full)

    def create_files(self):
        """produce output and notify when ready
        """
        self.do_creation()
        self.gui.show_message(self.title, 'Done')

    def help(self):
        """show some help info
        """
        self.gui.show_message('Keyboard Shortcuts', '\n'.join(self.helpitems))

    def exit(self):
        """close the application
        """
        mru_filename.write_text('\n'.join(self._mru_items) + '\n')
        self.gui.close()

    def check_letter_assignment(self):
        """Check if all drum instruments are assigned a letter
        """
        msg = ''
        samples, letters, printseq = [], [], ''

        # get all letters assigned to sample
        all_item_texts = [self.mark_samples.item(x).text() for x in range(len(self.mark_samples))]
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
            for x in set(''.join(list(letters))):
                if x not in printseq:
                    new = self.gui.create_dummy_listitem(f'dummy_sample ({x})')
                    if first:
                        first = False
                        self.gui.unselect_selected_listitems(self.mark_samples)
                        for item in self.mark_samples.selectedItems():
                            item.setSelected(False)
                    self.gui.select_item(new)
                    self.gui.enable_field(self.remove_button, True)
                    ready = False
            if not ready:
                msg = ('Please relocate the dummy sample(s)'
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
        return str(pathlib.Path(self.newdir) / f'{self.dts}-{self.ftype}-{name}')

    # niet nodig, zit alleen in de uitgesterde code
    # @staticmethod
    # def list_items(listbox):
    #     """retrieve list of items listed in listbox
    #     """
    #     return [listbox.item(i).text() for i in range(len(listbox))]

    # def process_modfile(self):
    #     """Create output for NoiseTracker/SoundTracker/MadTracker module
    #     """
    #     drums = []
    #     nondrums = []
    #     samples, letters, printseq = self._assigned

    #     for num, data in self.loaded.samples.items():
    #         if data[0] in samples:
    #             ix = samples.index(data[0])
    #             drums.append((num + 1, letters[ix]))

    #     for name in list_items(self.list_samples):
    #         ix = {y[0]: x for x, y in self.loaded.samples.items()}[name]
    #         nondrums.append((ix + 1, name))

    #     with open(self.get_general_filename(), "w") as out:
    #         if drums:
    #             self.loaded.print_general_data(drums, self.check_full.isChecked(), out)
    #         else:
    #             self.loaded.print_general_data(full=self.check_full.isChecked(), _out=out)
    #     self.loaded.prepare_print_instruments(nondrums)
    #     self.loaded.prepare_print_drums(printseq)
    #     options = (self.max_events.value(), self.check_nonempty.isChecked())
    #     if self.check_allinone.isChecked():
    #         druminst = [(x, y) for x, y in drums if len(y) == 1]
    #         log(f'calling print_all_instruments_full with args {nondrums} {druminst} {printseq} '
    #             '{options} {self.get_general_filename()}')
    #         with open(self.get_general_filename(), 'a') as _out:
    #             self.loaded.print_all_instruments_full(nondrums, druminst, printseq, options, _out)
    #         return
    #     if drums:
    #         with open(self.get_drums_filename(), "w") as out:
    #             if self.check_full.isChecked():
    #                 self.loaded.print_drums_full(printseq, options, out)
    #             else:
    #                 self.loaded.print_drums(printseq, out)
    #     for number, name in nondrums:
    #         with open(self.get_instrument_filename(name), "w") as out:
    #             if self.check_full.isChecked():
    #                 self.loaded.print_instrument_full(number, options, out)
    #             else:
    #                 self.loaded.print_instrument(number, out)

    # def process_midifile(self):
    #     """Create output for MIDI

    #     this is assuming I only have midi files that use a separate drum track
    #     (instead of several tracks with one drum instrument each)
    #     """
    #     options = (self.max_events.value(), self.check_nonempty.isChecked())
    #     with open(self.get_general_filename(), "w") as _out:
    #         self.loaded.print_general_data(full=self.check_full.isChecked(), stream=_out)
    #     self.loaded.prepare_print_instruments()
    #     # kijken of er dubbele namen zijn
    #     test, dubbel = set(), set()
    #     for trackno, data in self.loaded.instruments.items():
    #         if data[0] in test:
    #             dubbel.add('-'.join((data[0], str(trackno))))
    #         else:
    #             test.add(data[0])
    #     if self.check_allinone.isChecked():
    #         inst_list = list_items(self.list_samples)
    #         inst_list += [x.rsplit(' ', 1)[0] for x in list_items(self.mark_samples)]
    #         with open(self.get_general_filename(), 'a') as _out:
    #             self.loaded.print_all_instruments_full(inst_list, options, _out)
    #         return
    #     for trackno, name in self.loaded.instruments.items():
    #         with open(self.get_instrument_filename(name), 'w') as _out:
    #             if self.check_full.isChecked():
    #                 unlettered = self.loaded.print_instrument_full(trackno, options, _out)
    #             else:
    #                 unlettered = self.loaded.print_instrument(trackno, _out)
    #         if unlettered:
    #             qtw.QMessageBox.information(self, self.title, '\n'.join(unlettered))

    # def process_medfile(self):
    #     """Create output for (Octa)Med module
    #     """
    #     drums = []
    #     nondrums = []
    #     samples, letters, printseq = self._assigned
    #     options = (self.max_events.value(), self.check_nonempty.isChecked())

    #     for num, name in enumerate(self.loaded.samplenames):
    #         name = name[1]
    #         if name in samples:
    #             ix = samples.index(name)
    #             drums.append((num + 1, letters[ix]))

    #     for name in list_items(self.list_samples):
    #         ix = [y for x, y in self.loaded.samplenames].index(name)
    #         nondrums.append((ix + 1, name))

    #     with open(self.get_general_filename(), "w") as out:
    #         if drums:
    #             log(f'calling print_general_data with args {drums} {self.check_full.isChecked()}'
    #                 ' {out}')
    #             self.loaded.print_general_data(drums, self.check_full.isChecked(), out)
    #         else:
    #             log(f'calling print_general_data with args {self.check_full.isChecked()} {out}')
    #             self.loaded.print_general_data(full=self.check_full.isChecked(), _out=out)
    #     log(f'calling prepare_print_instruments with argument {nondrums}')
    #     self.loaded.prepare_print_instruments(nondrums)
    #     self.loaded.prepare_print_drums(printseq)
    #     if self.check_allinone.isChecked():
    #         with open(self.get_general_filename(), 'a') as _out:
    #             self.loaded.print_all_instruments_full(nondrums, printseq,
    #                                                    options, _out)
    #         return
    #     if drums:
    #         with open(self.get_drums_filename(), "w") as out:
    #             if self.check_full.isChecked():
    #                 ## self.loaded.print_drums_full(drums, printseq, options, out)
    #                 self.loaded.print_drums_full(printseq, options, out)
    #             else:
    #                 ## self.loaded.print_drums(drums, printseq, out)
    #                 self.loaded.print_drums(printseq, out)
    #     for number, name in nondrums:
    #         with open(self.get_instrument_filename(name), "w") as out:
    #             if self.check_full.isChecked():
    #                 self.loaded.print_instrument_full(name, options, out)
    #             else:
    #                 log(f'calling print_instrument with args {number} {out}')
    #                 self.loaded.print_instrument(number, out)

    # def process_mmpfile(self):
    #     """Create output for LMMS project
    #     """
    #     drumsamples, letters, printseq = self._assigned
    #     inst_samples = [self.list_samples.item(x).text() for x in range(self.list_samples.count())]
    #     sample_map = list(zip(drumsamples, letters))
    #     drumkits = [x for x, y in sample_map if y == '*']

    #     with open(self.get_general_filename(), "w") as _out:
    #         #  log('calling self.loaded.print_general_data with args {} {} {}'.format(
    #         #      inst_samples, self.check_full.isChecked(), _out))
    #         #  self.loaded.print_general_data(inst_samples, self.check_full.isChecked(),
    #         #      _out)
    #         log(f'calling print_general_data with args {drumkits} {self.check_full.isChecked()}'
    #             ' {_out}')
    #         self.loaded.print_general_data(drumkits, self.check_full.isChecked(), _out)

    #     #  log('calling self.loaded.prepare_print_instruments with argument {}'.format(
    #     #      [x for x, y in sample_map if y == '*']))
    #     log(f'calling prepare_print_instruments with argument {drumkits}')
    #     self.loaded.prepare_print_instruments(drumkits)
    #     # m.z. self.loaded.prepare_print_instruments(inst_samples) ?
    #     if self.loaded.bbtracknames:
    #         log(f'calling prepare_print_beat_bassline with args {sample_map} {printseq}')
    #         self.loaded.prepare_print_beat_bassline(sample_map, printseq)
    #     options = (self.max_events.value(), self.check_nonempty.isChecked())
    #     if self.check_allinone.isChecked():
    #         # instlist = [x.rsplit(' ', 1) for x in list_items(self.list_samples)]
    #         with open(self.get_general_filename(), 'a') as _out:
    #             log(f'calling print_all_instruments_full with args {inst_samples} {printseq}'
    #                 ' {options} {_out}')
    #             self.loaded.print_all_instruments_full(inst_samples, printseq, options, _out)
    #         return

    #     if [x for x, y in sample_map if y != '*']:
    #         if self.loaded.bbtracknames:
    #             with open(self.get_instrument_filename('bbdrums'), "w") as _out:
    #                 if self.check_full.isChecked():
    #                     log(f'calling print_beat_bassline_full with args {printseq} {options} {_out}')
    #                     self.loaded.print_beat_bassline_full(printseq, options, _out=_out)
    #                 else:
    #                     log(f'calling print_beat_bassline with args {sample_map} {printseq} {_out}')
    #                     self.loaded.print_beat_bassline(sample_map, printseq, _out=_out)
    #         else:
    #             with open(self.get_drums_filename(), "w") as _out:
    #                 log(f'calling print_drums with args {sample_map} {printseq} {_out}')
    #                 self.loaded.print_drums(sample_map, printseq, _out)

    #     for trackname in [x for x, y in sample_map if y == '*']:
    #         with open(self.get_instrument_filename(trackname), "w") as _out:
    #             if self.check_full.isChecked():
    #                 log(f'calling print_instrument_full with args {trackname} {options} {_out}')
    #                 unlettered = self.loaded.print_instrument_full(trackname, options, _out=_out)
    #             else:
    #                 log(f'calling print_drumtrack with args {trackname} {_out}')
    #                 unlettered = self.loaded.print_drumtrack(trackname, _out=_out)
    #         if unlettered:
    #             qtw.QMessageBox.information(self, self.title, '\n'.join(unlettered))

    #     for trackname in inst_samples:
    #         with open(self.get_instrument_filename(trackname), "w") as _out:
    #             if self.check_full.isChecked():
    #                 log(f'calling print_instrument_full with args {trackname} {options} {_out}')
    #                 self.loaded.print_instrument_full(trackname, options, _out=_out)
    #             else:
    #                 log(f'calling print_instrument with args {trackname} {_out}')
    #                 self.loaded.print_instrument(trackname, _out)

    # def process_rppfile(self):
    #     """Create output for Reaper project

    #     this is assuming I only have projects that use MIDI data
    #     where drums are in a separate track instead of one drum per track
    #     """
    #     with open(self.get_general_filename(), 'w') as _out:
    #         self.loaded.print_general_data(self.check_full.isChecked(), _out)
    #     # kijken of er dubbele namen zijn
    #     test, dubbel = set(), set()
    #     # for trackno, data in self.loaded.instruments.items():
    #     for data in self.loaded.instruments.values():
    #         if data in test:
    #             dubbel.add(data)
    #         else:
    #             test.add(data)
    #     self.loaded.prepare_print_instruments()
    #     options = (self.max_events.value(), self.check_nonempty.isChecked())
    #     if self.check_allinone.isChecked():
    #         inst_list = list_items(self.list_samples)
    #         inst_list += [x.rsplit(' ', 1)[0] for x in list_items(self.mark_samples)]
    #         with open(self.get_general_filename(), 'a') as _out:
    #             self.loaded.print_all_instruments_full(inst_list, options, _out)
    #         return
    #     for trackno, data in self.loaded.instruments.items():
    #         name = data
    #         if name in dubbel:
    #             name += '-' + str(trackno)
    #         with open(self.get_instrument_filename(name), 'w') as _out:
    #             if self.check_full.isChecked():
    #                 unlettered = self.loaded.print_instrument_full(trackno, options, _out)
    #             else:
    #                 unlettered = self.loaded.print_instrument(trackno, _out)
    #         if unlettered:
    #             qtw.QMessageBox.information(self, self.title, '\n'.join(unlettered))

    # def process_xmfile(self):
    #     """create output for eXtended Module
    #     """
    #     drums = []
    #     nondrums = []
    #     samples, letters, printseq = self._assigned
    #     samples_2 = [self.list_samples.item(x).text().split()[0] for x in range(
    #         len(self.list_samples))]

    #     for num, name in enumerate(self.loaded.samplenames):
    #         name = name[1]
    #         if name in samples:
    #             ix = samples.index(name)
    #             drums.append((num + 1, letters[ix]))
    #         elif name in samples_2:
    #             ix = samples_2.index(name)
    #             nondrums.append((num + 1, name))

    #     with open(self.get_general_filename(), "w") as out:
    #         if drums:
    #             self.loaded.print_general_data(drums, self.check_full.isChecked(),
    #                                            out)
    #         else:
    #             self.loaded.print_general_data(full=self.check_full.isChecked(),
    #                                            _out=out)
    #     self.loaded.prepare_print_instruments(nondrums)
    #     self.loaded.prepare_print_drums(printseq)
    #     options = (self.max_events.value(), self.check_nonempty.isChecked())
    #     if self.check_allinone.isChecked():
    #         with open(self.get_general_filename(), 'a') as _out:
    #             nondrums = [(x + 1, y) for x, y in enumerate(
    #                 list_items(self.list_samples))]
    #             self.loaded.print_all_instruments_full(nondrums, printseq, options,
    #                                                    _out)
    #         return
    #     if drums:
    #         with open(self.get_drums_filename(), "w") as out:
    #             if self.check_full.isChecked():
    #                 ## self.loaded.print_drums_full(drums, printseq, options, out)
    #                 self.loaded.print_drums_full(printseq, options, out)
    #             else:
    #                 ## self.loaded.print_drums(drums, printseq, out)
    #                 self.loaded.print_drums(printseq, out)
    #     for number, name in nondrums:
    #         with open(self.get_instrument_filename(name), "w") as out:
    #             if self.check_full.isChecked():
    #                 self.loaded.print_instrument_full(number, options, out)
    #             else:
    #                 self.loaded.print_instrument(number, out)

    @waiting_cursor
    def do_creation(self):
        """create output file(s)
        """
        msg = ''
        if not self.loaded:
            msg = 'Please load a module first'
        if not msg:
            msg = self.check_letter_assignment()
        if msg:
            self.gui.show_message(self.title, msg)
            return

        pathlib.Path(self.newdir).mkdir(exist_ok=True, parents=True)
        self.dts = datetime.datetime.today().strftime('%Y%m%d%H%M%S')

        self.loaded.short_format = not self.check_align.isChecked()
        self.loaded.show_continual = self.check_full.isChecked()
        # go_dict = {'mod': self.process_modfile,
        #            'mid': self.process_midifile,
        #            'xm': self.process_xmfile,
        #            'med': self.process_medfile,
        #            'mmp': self.process_mmpfile,
        #            'mmpz': self.process_mmpfile,
        #            'rpp': self.process_rppfile}
        # go_dict[self.ftype]()
        unlettered = self.loaded.process(self)
        if unlettered:
            self.gui.show_message(self.title, '\n'.join(unlettered))


def main():
    "main function"
    Reader().run()


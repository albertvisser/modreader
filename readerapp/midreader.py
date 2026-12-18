"""ModReaderGui - data processing for MIDI file format

routines nog wat verder opgesplitst voor makkelijker testen
"""
import pathlib
import subprocess
import csv
import collections
from readerapp import shared


class MidiFile:
    """Main processing class
    """
    def __init__(self, filename):
        """convert the midi file into a csv and read and interpret that to
        build the internal data collection
        """
        self.filename = filename
        self.weirdness = []   # wordt in _read_trackdata ingesteld
        self.resolution = -1  # wordt in _read_trackdata ingesteld
        outfile = pathlib.Path(self.filename).with_suffix('.csv').name
        outfile = pathlib.Path('/tmp') / outfile
        subprocess.run(['midicsv', self.filename, str(outfile)], check=False)
        trackdata, instruments = self._read_trackdata(outfile)
        self.patterns, self.pattern_lists = self._build_patterndata(trackdata)
        self.instruments = self._deduplicate_instruments(instruments)
        drumchnl = 10
        self.nondrums = [x[0] for x in self.instruments.values() if x[1] != drumchnl]
        self.drums = [x[0] + " (*)" for x in self.instruments.values() if x[1] == drumchnl]

    def _read_trackdata(self, outfile):
        """first pass: read the midi channel data from the csv into "tracks"
        """
        trackdata = collections.defaultdict(set)
        instruments = {}
        with outfile.open() as _in:
            csvdata = csv.reader(_in)
            for line in csvdata:
                track, tick, event, *data = line
                track = int(track) - 1
                tick = int(tick)
                event = event.strip()
                if track == -1 and event == 'Header':
                    self.resolution = int(data[2])
                elif event == 'Title_t':
                    test = data[0].strip(' "')
                    if test:
                        instruments[track] = [test, '']
                elif event == 'Note_on_c':
                    if not instruments[track][1]:
                        instruments[track][1] = int(data[0]) + 1
                    elif int(data[0]) + 1 != instruments[track][1]:
                        self.weirdness.append(f'in-track channel change on track {track}'
                                              f' at time {tick}')
                    if int(data[2]) != 0:   # don't count velocity set to 0
                        trackdata[track].add((tick, int(data[1])))
        return trackdata, instruments

    def _build_patterndata(self, trackdata):
        """second pass: break up channel events into equal-length "patterns"
        """
        patterns = {}
        pattern_lists = {}  # collections.defaultdict(list)
        duration = self.resolution // 4
        for trackno, track in trackdata.items():
            pattern_data = collections.defaultdict(lambda: collections.defaultdict(list))
            for timing, pitch in sorted(track):
                notestart = timing // duration
                pattern_no = notestart // shared.tick_factor
                pattern_start = pattern_no * shared.tick_factor
                pattern_data[pattern_no][pitch].append(notestart - pattern_start)
            patterns_for_track = []
            pattern_list_for_track = []
            for pattern_no, pattern in pattern_data.items():
                try:
                    pattern_id = patterns_for_track.index(pattern)
                except ValueError:
                    pattern_id = len(patterns_for_track)
                    patterns_for_track.append(pattern)
                pattern_list_for_track.append((pattern_no, pattern_id))
            # self.patterns[trackno] = [(x, y) for x, y in enumerate(patterns)]
            patterns[trackno] = list(enumerate(patterns_for_track))
            pattern_lists[trackno] = pattern_list_for_track
        return patterns, pattern_lists

    def _deduplicate_instruments(self, instruments):
        "only keep instruments from the first track they appear on"
        # dit haalt wel de instrumenten weg waar geen noten voor zijn maar is geen ontdubbelen
        # daarvoor moet je kijken naar of val[0] al eerder voorgekomen is
        to_pop = []
        for key, val in instruments.items():
            if not val[1]:
                to_pop.append(key)
        for key in to_pop:
            instruments.pop(key)
        return instruments

    def process(self, mainapp, options):
        """Create output for MIDI

        this is assuming I only have midi files that use a separate drum track
        (instead of several tracks with one drum instrument each)
        """
        result, errors = [], []
        self.prepare_print_instruments()
        data = self.print_general_data(full=options['continuous'])
        if options['to_screen']:
            result.append(('general', data))
        else:
            with open(mainapp.get_general_filename(), "w") as _out:
                for item in data:
                    print(item.rstrip(), file=_out)
        if options['single_file']:
            inst_list = mainapp.list_items(mainapp.list_samples)
            inst_list += [x.rsplit(' ', 1)[0] for x in mainapp.list_items(mainapp.mark_samples)]
            data = self.print_all_instruments_full(inst_list, options)
            if options['to_screen']:
                result[0][1].extend(data)
            else:
                with open(mainapp.get_general_filename(), 'a') as _out:
                    for item in data:
                        print(item.rstrip(), file=_out)
            return result, errors
        # kijken of er dubbele namen zijn
        test, dubbel = set(), set()
        for trackno, data in self.instruments.items():
            if data[0] in test:
                dubbel.add('-'.join((data[0], str(trackno))))
            else:
                test.add(data[0])
        for trackno, data in self.instruments.items():
            name = data[0]
            if name in dubbel:
                name += '-' + str(trackno)
            if options['continuous']:
                data = self.print_instrument_full(trackno, options)
            else:
                data = self.print_instrument(trackno)
            if options['to_screen']:
                result.append((name, data))
            else:
                with open(mainapp.get_instrument_filename(name), 'w') as _out:
                    for item in data:
                        print(item.rstrip(), file=_out)
        return result, errors

    def prepare_print_instruments(self):
        """build complete timeline for (drum & regular) instrument events
        """
        self.all_track_notes = collections.defaultdict(lambda: collections.defaultdict(list))
        self.all_notevals = collections.defaultdict(set)
        self.total_length = 0
        for trackno, trackdata in self.instruments.items():
            is_drumtrack = trackdata[1] == shared.drum_channel

            for _, pattdict in self.patterns[trackno]:
                self.all_notevals[trackno].update(list(pattdict.keys()))
            pattlist = []
            seq = 0
            for pattseq, pattnum in sorted(self.pattern_lists[trackno]):
                while pattseq > seq:
                    pattlist.append((seq, -1))
                    seq += 1
                pattlist.append((pattseq, pattnum))
                seq += 1
            for pattseq, pattnum in pattlist:
                empty_event = shared.empty[is_drumtrack]
                if pattnum == -1:
                    for note in self.all_notevals[trackno]:
                        self._add_empty_line(trackno, note, empty_event)
                else:
                    note = self._build_pattern_from_notedata(trackno, pattnum, empty_event,
                                                             is_drumtrack)
            test = len(self.all_track_notes[trackno][note])
            ## print(test)
            self.total_length = max(test, self.total_length)

    def _build_pattern_from_notedata(self, trackno, pattnum, empty_event, is_drumtrack):
        """assemble the notes into a two-dimensional printable pattern
        """
        note = None
        patterns = dict(self.patterns[trackno])
        for note in self.all_notevals[trackno]:
            if note in patterns[pattnum]:
                events = patterns[pattnum][note]
                for tick in range(shared.per_line):
                    if tick in events:
                        if is_drumtrack:
                            to_append = shared.get_inst_name(note + shared.note2drums)
                        else:
                            to_append = shared.get_note_name(note)
                    else:
                        to_append = empty_event
                    self.all_track_notes[trackno][note].append(to_append)
            else:
                self._add_empty_line(trackno, note, empty_event)
        return note

    def _add_empty_line(self, trackno, note, empty_event):
        "insert an empty event line to the pattern"
        self.all_track_notes[trackno][note].extend([empty_event] * shared.per_line)

    def print_general_data(self, full=False):
        """create the "overview" file (sample and pattern lists)
        """
        data = shared.build_header("module", self.filename)
        data.extend(shared.build_inst_list([(x, f'{y[0]} (chn. {y[1]})')
                                            for x, y in self.instruments.items()]))
        if self.weirdness:
            data.extend([''] + self.weirdness)
        if not full:
            data.extend(shared.build_patt_header())
            for track, patterns in self.pattern_lists.items():
                patt_list = []
                i = 0
                for seq, num in patterns:
                    while seq > i:
                        patt_list.append(-1)
                        i += 1
                    if seq == i:
                        patt_list.append(num + 1)
                        i += 1
                data.extend(shared.build_patt_list(track, self.instruments[track][0], patt_list))
        return data

    def print_instrument(self, trackno):
        """print the events for an instrument as a piano roll

        trackno is the number of the midi track / sample to print data for
        stream is a file-like object to write the output to
        """
        data = []
        unlettered = set()
        is_drumtrack = self.instruments[trackno][1] == shared.drum_channel
        for number, pattern in self.patterns[trackno]:
            data.append(shared.patt_start.format(number + 1))
            printables = []
            for pitch, event_list in pattern.items():
                if not event_list:  # komt niet voor: geen events, dan ook geen pitch
                    continue
                notestr, key, message = shared.analyze_pitch(pitch, is_drumtrack)
                if message:
                    unlettered.add(message)
                printstr = [shared.line_start]
                index = 0
                for event in event_list:
                    while index < event:
                        printstr.append(shared.empty[is_drumtrack])
                        index += 1
                    printstr.append(notestr)
                    index += 1
                while index < shared.per_line:
                    printstr.append(shared.empty[is_drumtrack])
                    index += 1
                if not is_drumtrack:
                    printstr[0] = printstr[0][:-1]
                printables.append((key, shared.sep[is_drumtrack].join(printstr)))
            printables.sort()
            if not is_drumtrack:
                printables.reverse()
            for key, line in printables:
                data.append(line)
            data.append('')
        for x in sorted(unlettered):
            data.append(x)
        # return unlettered
        return data

    def print_instrument_full(self, trackno, opts):
        """output an instrument timeline to a separate file/stream

        trackno indicates the instrument to process
        opts indicates how many events per line and whether to print "empty" lines
        """
        data = []
        # breakpoint()
        interval = opts["max_events"]
        is_drumtrack = self.instruments[trackno][1] == shared.drum_channel
        track_notes = self.all_track_notes[trackno]

        empty_event = shared.empty[is_drumtrack]
        notes_to_show = self._build_notelist(self.all_notevals[trackno], is_drumtrack)
        if is_drumtrack and opts["short_format"]:
            interval *= 2

        sep = shared.eventsep(is_drumtrack, opts["short_format"])
        empty_line = sep.join(interval * [empty_event])
        for eventindex in range(0, self.total_length, interval):
            if eventindex + interval > self.total_length:
                empty_line = sep.join((self.total_length - eventindex) * [empty_event])
            outopts = '', empty_line, sep, opts["crop_empty"]
            if result := self._print_instrument_track_data(notes_to_show, track_notes, eventindex,
                                                           eventindex + interval, outopts):
                data.append(result)
            else:
                data.append(shared.empty[is_drumtrack])
            data.append('')
        return data

    def print_all_instruments_full(self, instlist, opts):
        """output all instrument timelines to the "general" file

        instlist indicates the top-to-bottom sequence of instruments
        opts indicates how many events per line and whether to print "empty" lines
        """
        data = []
        interval = opts["max_events"]
        inst2sam = {y[0]: (x, y) for x, y in self.instruments.items()}
        for eventindex in range(0, self.total_length, interval):
            for instname in instlist:
                trackno, trackdata = inst2sam[instname]
                is_drumtrack = trackdata[1] == shared.drum_channel
                sep = shared.eventsep(is_drumtrack, opts["short_format"])
                empty_event = shared.empty[is_drumtrack]
                empty_line = sep.join(interval * [empty_event])
                if eventindex + interval > self.total_length:
                    empty_line = sep.join((self.total_length - eventindex) * [empty_event])
                track_notes = self.all_track_notes[trackno]
                notes_to_show = self._build_notelist(self.all_notevals[trackno], is_drumtrack)

                if is_drumtrack:
                    data.append('drums:')
                else:
                    data.append(f'{instname}:')
                outopts = '   ', empty_line, sep, opts["crop_empty"]
                if result := self._print_instrument_track_data(notes_to_show, track_notes,
                                                               eventindex, eventindex + interval,
                                                               outopts):
                    data.append(result)
                else:
                    data.append(f'{outopts[0]}{empty_event}')
                data.append('')
            data.append('')
        return data

    @staticmethod
    def _build_notelist(notevals, is_drumtrack):
        if is_drumtrack:
            notes_to_show = sorted(notevals, key=lambda x: shared.standard_printseq.index(
                shared.get_inst_name(x + shared.note2drums)))
        else:
            notes_to_show = reversed(sorted(notevals))
        return list(notes_to_show)

    def _print_instrument_track_data(self, notes_to_show, track_notes, start, end, outopts):
        prefix, empty_line, sep, crop = outopts
        printed = []
        for note in notes_to_show:
            notes = track_notes[note]
            line = sep.join(notes[start:end])
            if not (crop and (line == empty_line or not line)):
                printed.append(f'{prefix}{line}')
        return ''.join(printed)

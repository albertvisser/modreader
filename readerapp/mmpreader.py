"""ModReaderGui - data processing for LMMS project file
"""
import pathlib
import subprocess
import collections
try:
    import lxml.etree as et
except ImportError:
    import xml.etree.ElementTree as et
from readerapp import shared


class MMPFile:
    """Main processing class
    """
    def __init__(self, filename):
        self.filename = filename
        root = self._get_xml_data()
        # self.tracknames, self.pattern_starts, trackdata, trackdata_split = self._get_track_data(root)
        self.tracknames, trackdata, trackdata_split = self._get_track_data(root)
        self.patternstarts, self.patterndata = self._tracks_to_patterns(trackdata)
        self.patternstarts_split, self.patterndata_split = self._tracks_to_patterns_split(trackdata_split)
        # self.bbtracknames, bbtrackdata, bbtrackdata_split, bbtracklen = self._get_bbtrack_data(root)
        self.bbtracknames, bbtrackdata, bbtrackdata_split = self._get_bbtrack_data(root)
        self.bbpatterndata = self._bbtracks_to_patterns(bbtrackdata)  # , bbtracklen)
        self.bbpatterndata_split = self._bbtracks_to_patterns_split(bbtrackdata_split)
        self.bbpatternstarts = self._get_bbpatternstarts(root)
        # nondrums en drums zijn alleen t.b.v. het aanroepende programma
        self.nondrums = self.tracknames
        if self.bbtracknames:
            self.drums = [f'{x} ({x[0]})' for x in self.bbtracknames]
        else:
            self.drums = []
        # de split versies van self.(bb)patterndata lijken gebruikt te worden voor het apart printen
        # en de niet split versies voor het full printen
        # self.pattern_starts lijkt verder niet gebruikt te worden (ook niet in het origineel)
        # van self.patternstarts lijkt alleen de split versie gebruikt te wordden (general_data)
        # van self.bbpatternstarts is maar 1 versie - gebruikt in general en prepare

    def _get_xml_data(self):
        """unpack the project file if necessary, then read the XML into a internal data structure
        """
        project_file = pathlib.Path(self.filename)
        mmpz_time = project_file.stat().st_mtime
        project_name = project_file.stem
        project_copy = pathlib.Path(f'/tmp/{project_name}.mmp')
        try:
            mmp_time = project_copy.stat().st_mtime
        except FileNotFoundError:
            mmp_time = 0
        if mmp_time < mmpz_time:
            with project_copy.open('w') as _out:
                subprocess.run(['lmms', 'dump', self.filename], stdout=_out, check=False)
        data = et.ElementTree(file=str(project_copy))
        return data.getroot()

    def _get_track_data(self, root):
        """getting the regular instruments

        read the tracks and collect them by trackname (== sample name)
        return the patterns in continuous format as well as unique patterns separately ("split")
        """
        tracks = root.findall('./song/trackcontainer/track[@type="0"]')
        tracknames = {x.get("name") for x in tracks}
        trackdata = collections.defaultdict(list)
        trackdata_split = collections.defaultdict(list)
        # pattern_starts = collections.defaultdict(dict)
        for name in sorted(tracknames):
            for tracknum, track in enumerate(tracks):
                if track.get('name') != name:
                    continue
                # data, data_split, pattstarts = self._read_track(track)
                # breakpoint()
                data, data_split = self._read_track(track)
                trackdata[name].extend(data)
                trackdata_split[name].extend(data_split)
                # pattern_starts[name][tracknum] = pattstarts
        # return tracknames, pattern_starts, trackdata, trackdata_split
        # breakpoint()
        return tracknames, trackdata, trackdata_split

    def _tracks_to_patterns(self, trackdata):
        """reorder the data for continuous display per instrument
        """
        patternstarts = collections.defaultdict(list)
        patterndata = collections.defaultdict(list)
        for name, data in trackdata.items():
            # for start, pattern, pattlen in sorted(data):
            for start, pattern in sorted(data):
                patterndata[name].append((start, pattern))  # , pattlen))
                patternstarts[name].append(start)
        return patternstarts, patterndata

    def _tracks_to_patterns_split(self, trackdata_split):
        """reorder the data for display per instrument per pattern
        """
        maxpattnum = 0
        for data in trackdata_split.values():
            newmax = max(x[0] for x in data)
            maxpattnum = max(newmax, maxpattnum)
        maxpattnum += 1
        patternstarts = collections.defaultdict(lambda: maxpattnum * [-1])
        patterndata = collections.defaultdict(list)
        for name, data in trackdata_split.items():
            pattnum = 0     # start with 1
            buffer = []
            for seq, pattern, pattlen in sorted(data):
                try:
                    pattern_number = buffer.index(sorted(pattern)) + 1
                except ValueError:
                    buffer.append(sorted(pattern))
                    pattnum += 1
                    patterndata[name].append((pattern, pattlen))
                    pattern_number = pattnum
                patternstarts[name][seq] = pattern_number
        return patternstarts, patterndata

    def _get_bbtrack_data(self, root):
        """analyze beat/bassline tracks
        for getting the instruments and patterns per instrument involved
        """
        bbtracks = root.findall('.//bbtrack/trackcontainer/track')
        bbtracknames = [x.get("name") for x in bbtracks]
        bbtrackdata = collections.defaultdict(dict)
        bbtrackdata_split = collections.defaultdict(list)
        # bbtracklen = collections.defaultdict(list)
        for name in bbtracknames:
            for track in bbtracks:
                if track.get('name') != name:
                    continue
                # data, data_split, pattstarts = self._read_track(track)
                data, data_split = self._read_track(track, bbtrack=True)
                for pattnum, pattdata in enumerate(data):
                    if pattdata[1]:
                        bbtrackdata[pattnum + 1][name] = pattdata[1]
                        # bbtracklen[pattnum + 1].append(pattdata[2])
                bbtrackdata_split[name].append([x[:2] for x in data_split])
        return bbtracknames, bbtrackdata, bbtrackdata_split # , bbtracklen

    def _bbtracks_to_patterns(self, bbtrackdata):  # , bbtracklen):
        """reorder the data for continuous display per instrument
        """
        bbpatterndata = {}
        for pattnum, pattdata in bbtrackdata.items():
            bbpatterndata[pattnum] = (pattdata,)
        return bbpatterndata

    def _bbtracks_to_patterns_split(self, bbtrackdata_split):
        """reorder the data for display per instrument per pattern
        """
        drumtracks = collections.defaultdict(list)
        for name, data in bbtrackdata_split.items():
            # for num, track, pattlen in data[0]:
            for num, track in data[0]:
                if track:
                    drumtracks[num].append((name, track))  # , pattlen))
        return drumtracks

    def _get_bbpatternstarts(self, root):
        """getting the real pattern starts
        """
        tracks = root.findall('./song/trackcontainer/track[@type="1"]')
        bbeventslist = []
        for tracknum, track in enumerate(tracks):
            for bbtco in track.findall('bbtco'):
                pos = int(bbtco.get('pos'))
                leng = int(bbtco.get('len'))
                bbeventslist.append((pos, tracknum + 1, leng))
        return list(sorted(bbeventslist))

    def _read_track(self, track, bbtrack=False):
        """helper method to break up a track into note events
        """
        patterns, patterns_split = [], []
        # pattstarts = []
        pattlist = track.findall('pattern')
        for patt in pattlist:
            pattstart = int(patt.get('pos'))
            factor = shared.time_unit // 2 if bbtrack else shared.time_unit
            pattstart_split = pattstart // factor
            # shared.time_unit // 2
            # pattstart_split = pattstart // shared.time_unit
            pattlen = int(patt.get('len', 0))  # shared.time_unit)) -
            if not pattlen:
                for note in patt.findall('note'):
                    pattlen += int(note.get('len'))
            pattlen_split = pattlen // shared.timing_unit
            # pattlen_split = 32  # laten we het eens proberen met een vaste waarde
            notes, notes_split = [], []
            notelist = patt.findall('note')
            notecount = 0
            for note in notelist:
                notestart = int(note.get('pos'))
                notestart_split = notestart // shared.timing_unit
                if notestart_split >= notecount + shared.per_line:
                    patterns_split.append((pattstart_split, notes_split, shared.per_line))
                    # pattlen_split -= shared.per_line
                    pattstart_split += 1
                    notecount += shared.per_line
                    notes_split = []
                notes_split.append((int(note.get('key')), notestart_split - notecount))
                notes.append((int(note.get('key')), notestart))
                # als lengte kan ik me proberen te behelpen met pos + len van de laatste note
                pattlen_split = (int(note.get('pos')) + int(note.get('len'))) // shared.timing_unit
            # of moet ik nog iets met shared.per_line doen?
            # pattstarts.append(pattstart)
            patterns.append((pattstart, notes))  # , pattlen))
            patterns_split.append((pattstart_split, notes_split, pattlen_split))
        return patterns, patterns_split  # , pattstarts

    def process(self, mainapp, options):
        """Create output for LMMS project
        """
        result = []
        drumsamples, letters, printseq = mainapp.assigned
        inst_samples = mainapp.list_items(mainapp.list_samples)
        sample_map = list(zip(drumsamples, letters))
        drumkits = [x for x, y in sample_map if y == '*']

        self.prepare_print_instruments(drumkits)
        # m.z. self.prepare_print_instruments(inst_samples) ?
        if self.bbtracknames:
            self.prepare_print_beat_bassline(sample_map, printseq)
        data = self.print_general_data(drumkits, options['continuous'])
        if options['to_screen']:
            result.append(('General', data))
        else:
            with open(mainapp.get_general_filename(), "w") as _out:
                for line in data:
                    print(line.rstrip(), file=_out)

        if options['single_file']:
            # instlist = [x.rsplit(' ', 1) for x in list_items(self.list_samples)]
            data = self.print_all_instruments_full(inst_samples, printseq, options)
            if options['to_screen']:
                result[0][1].extend(data)
            else:
                with open(mainapp.get_general_filename(), 'a') as _out:
                    for line in data:
                        print(line.rstrip(), file=_out)
            return result, []

        if [x for x, y in sample_map if y != '*']:
            if self.bbtracknames:
                if options['continuous']:
                    data = self.print_beat_bassline_full(printseq, options)
                else:
                    data = self.print_beat_bassline(sample_map, printseq)
                if options['to_screen']:
                    result.append(('Beat-bassline', data))
                else:
                    with open(mainapp.get_instrument_filename('bbdrums'), "w") as _out:
                        for line in data:
                            print(line.rstrip(), file=_out)
            else:
                data = self.print_drums(sample_map, printseq)
                if options['to_screen']:
                    result.append(('Drums', data))
                else:
                    with open(mainapp.get_drums_filename(), "w") as _out:
                        for line in data:
                            print(line.rstrip(), file=_out)

        unlettered = []
        for trackname in [x for x, y in sample_map if y == '*']:
            if options['continuous']:
                data = self.print_instrument_full(trackname, options)
            else:
                data, unlettered = self.print_drumtrack(trackname)
            if options['to_screen']:
                result.append((trackname, data))
            else:
                with open(mainapp.get_instrument_filename(trackname), "w") as _out:
                    for line in data:
                        print(line.rstrip(), file=_out)

        for trackname in inst_samples:
            if options['continuous']:
                data = self.print_instrument_full(trackname, options)
            else:
                data = self.print_instrument(trackname)
            if options['to_screen']:
                result.append((trackname, data))
            else:
                with open(mainapp.get_instrument_filename(trackname), "w") as _out:
                    for line in data:
                        print(line.rstrip(), file=_out)

        return result, unlettered

    def prepare_print_instruments(self, druminst=None):
        """build complete timeline for (drum & regular) instrument events
        """
        if not druminst:
            druminst = []
        self.druminst = druminst
        self.notes_data_dict = collections.defaultdict(dict)
        self.all_notes = collections.defaultdict(set)
        self.total_length = 0
        for trackname in self.tracknames:
            is_drumtrack = trackname in self.druminst
            # bepaal max. lengte
            pattstart, events = self.patterndata[trackname][-1]
            last_notestart = events[-1][1]
            for pattern in self.patterndata[trackname]:
                self.all_notes[trackname].update([x[0] for x in pattern[1]])
            ## total_length = int((start + len) / shared.timing_unit)
            current_length = (pattstart + last_notestart) // shared.timing_unit + 1
            self.total_length = max((current_length, self.total_length))
            empty = shared.empty[is_drumtrack]
            for note in self.all_notes[trackname]:
                self.notes_data_dict[trackname][note] = [empty] * self.total_length
            for start, pattern in self.patterndata[trackname]:
                for note, timing in pattern:
                    ## idx = int((start + timing) / shared.timing_unit)
                    idx = (start + timing) // shared.timing_unit
                    if is_drumtrack:
                        notename = shared.get_inst_name(note + shared.octave_length
                                                        + shared.note2drums)
                    else:
                        notename = shared.get_note_name(note + shared.octave_length)
                    self.notes_data_dict[trackname][note][idx] = notename
            ## print(notes_data_dict, file=_out)

    def prepare_print_beat_bassline(self, sample_list, printseq):
        """build complete timeline for beat_bassline events
        """
        self.total_bblength = 0
        if sample_list:
            instdict = dict(sample_list)
        self.total_bblength = sum([x[2] for x in self.bbpatternstarts])
        self.total_bblength //= shared.timing_unit
        for inst in printseq:
            self.notes_data_dict['bb'][inst] = [shared.empty_drums] * self.total_bblength
        for pattstart, pattnum, pattlen in self.bbpatternstarts:
            # pattdata, pattlen = self.bbpatterndata[pattnum]
            # self.total_bblength += pattlen
            # pattlen //= shared.timing_unit
            pattdata = self.bbpatterndata[pattnum][0]
            for instname in self.bbtracknames:
                if instname in pattdata:
                    for _, timing in pattdata[instname]:
                        note = instdict[instname]
                        indx = (pattstart + timing) // shared.timing_unit
                        self.notes_data_dict['bb'][note][indx] = note

    def print_general_data(self, sample_list=None, full=False):
        """create the "overview" file (sample and pattern lists)
        """
        if sample_list is None:
            sample_list = []
        data = shared.build_header("project", self.filename)
        data.extend(shared.build_inst_list([(i + 1, x) for i, x in enumerate(self.tracknames)]))
        if not full:
            data.extend(shared.build_patt_header())
            # breakpoint()
            for i, x in enumerate(self.tracknames):
                data.extend(shared.build_patt_list(i + 1, x, self.patternstarts_split[x]))
        if self.bbtracknames:   # is dit niet al in __init__ gebeurd (self.drums)?
            # self.drums is een verzameling voorkeuzes. Het nadeel van deze presentatie is
            # dat het resultaat van onderstaande kan verschillen van wat de gebruiker opgegeven heeft
            bb_inst = []
            for i, x in enumerate(self.bbtracknames):
                y = ''
                for ins, lett in sample_list:
                    if ins == x:
                        y = f'({lett})'
                        break
                # else:
                #     # waarschuwing geven dat druminstrument geen letter heeft (laatste unittest)?
                bb_inst.append((i + 1, f'{x} {y}'))
            data.extend(shared.build_inst_list(bb_inst, "Beat/Bassline instruments:"))
            if not full:
                data.extend(shared.build_patt_header("Beat/Bassline patterns:"))
                data.extend(shared.build_patt_list('', '', [x[1] for x in self.bbpatternstarts]))
        return data

    def print_instrument(self, trackname):
        """print the events for an instrument as a piano roll

        trackname is the name of the track / sample to print data for
        stream is a file-like object to write the output to
        """
        data = []
        for ix, pattdata in enumerate(self.patterndata_split[trackname]):
            pattern, pattlen = pattdata
            data.append(shared.patt_start.format(ix + 1))
            events = collections.defaultdict(list)
            notes = set()
            for pitch, ev in pattern:
                events[pitch].append(ev)
                notes.add(pitch)
            for pitch in reversed(sorted(notes)):
                printable = [shared.line_start[:-1]]
                out = False
                for i in range(pattlen):
                    if i in events[pitch]:
                        corr = pitch + shared.octave_length     # for comparability
                        printable.append(shared.get_note_name(corr))
                        out = True
                    else:
                        printable.append(shared.empty_note)
                if out:
                    data.append(' '.join(printable))
            data.append('')
        return data

    # v.w.b drums voorzie ik drie situaties:
    # - er worden beat/bassline tracks gebruikt
    #    hier moet ik nog in voorzien dat er niet alleen drums maar ook bas oid meedoet
    #    theoretisch, want zelf gebruik ik dat eigenlijk niet?
    def print_beat_bassline(self, sample_list, printseq):
        """collect the beat_bassline events and print them pattern by pattern
        """
        data = []
        for pattnum, pattern in sorted(self.bbpatterndata_split.items()):
            data.append(shared.patt_start.format(pattnum + 1))
            events = collections.defaultdict(list)
            # for pattname, pattevents, pattlen in pattern:
            for pattname, pattevents in pattern:
                for name, letter in sample_list:
                    if name == pattname:
                        pattlet = letter
                        break
                for ev in pattevents:
                    for letter in pattlet:
                        events[letter].append(ev[1])
            pattlen = self._determine_bbpattern_length(pattnum + 1) // shared.timing_unit
            for letter in printseq:
                printable = [shared.line_start]
                out = False
                for x in range(pattlen):
                    if x in events[letter]:
                        printable.append(letter)
                        out = True
                    else:
                        printable.append(shared.empty_drums)
                if out:
                    data.append(''.join(printable))
            data.append('')
        return data

    # - er word(t)(en) (een) midi drumtrack(s) gebruikt
    def print_drumtrack(self, trackname):
        """collect the drumtrack events and print them pattern by pattern
        """
        data = []
        unlettered = set()
        for ix, pattdata in enumerate(self.patterndata_split[trackname]):
            pattern, pattlen = pattdata
            data.append(shared.patt_start.format(ix + 1))
            events = collections.defaultdict(list)
            for pitch, ev in pattern:
                druminst = pitch + shared.octave_length + shared.note2drums
                notestr = shared.get_inst_name(druminst)   # niet shared.analyze_pitch?
                if notestr == '?':
                    unlettered.add(f'no letter found for `{shared.gm_drums[druminst][1]}`')
                elif notestr == '':
                    unlettered.add(f'{shared.gm_drums[druminst][1]}'
                                   f' not in standard printseq {shared.standard_printseq}')
                events[notestr].append(ev)
            for letter in shared.standard_printseq:
                printable = [shared.line_start]
                out = False
                for x in range(pattlen):
                    if x in events[letter]:
                        printable.append(letter)
                        out = True
                    else:
                        printable.append(shared.empty_drums)
                if out:
                    data.append(''.join(printable))
            data.append('')
        return data, [f'track {trackname}: {x}' for x in unlettered]

    # - er worden aparte instrumenten gebruikt (to be implemented)
    def print_drums(self, sample_list, printseq):
        """collect the drum instrument events and print them pattern by pattern
        """
        return []

    def _determine_bbpattern_length(self, pattnum):
        """bepaal de lengte van een gegeven bb pattern
        """
        for start, num, leng in self.bbpatternstarts:
            if num == pattnum:
                return leng
        return 0

    def print_instrument_full(self, trackname, opts):
        """output an instrument timeline to a separate file/stream

        trackname indicates the instrument to process
        opts indicates how many events per line and whether to print "empty" lines
        """
        data = []
        interval = opts["max_events"]
        is_drumtrack = trackname in self.druminst
        if is_drumtrack:
            interval *= 2
            notes_to_show = list(sorted(self.all_notes[trackname], key=get_druminst_order))
        else:
            notes_to_show = list(reversed(sorted(self.all_notes[trackname])))
        sep = shared.sep[is_drumtrack]
        empty_line = sep.join(interval * [shared.empty[is_drumtrack]])
        for eventindex in range(0, self.total_length, interval):
            if eventindex + interval > self.total_length:
                empty_line = sep.join(
                    (self.total_length - eventindex) * [shared.empty[is_drumtrack]])
            not_printed = True
            for note in notes_to_show:
                line = sep.join(self.notes_data_dict[trackname][note]
                                [eventindex:eventindex + interval])
                if result := shared.print_or_crop(line, empty_line, opts["crop_empty"]):
                    data.append(result)
                    not_printed = False
            if not_printed:
                data.append(empty_line)
            data.append('')
        return data

    def print_beat_bassline_full(self, printseq, opts):
        """output beat_bassline timeline to a separate file/stream

        printseq indicates the top-to-bottom sequence of the instruments
        opts indicates how many events per line and whether to print "empty" lines
        """
        data = []
        interval = opts["max_events"]
        sep = ''
        if opts["short_format"]:
            interval *= 2
        else:
            sep = shared.sep_long
        empty_line = sep.join(interval * [shared.empty_drums])
        for eventindex in range(0, self.total_bblength, interval):
            if eventindex + interval > self.total_bblength:
                empty_line = sep.join((self.total_bblength - eventindex) * [shared.empty_drums])
            not_printed = True
            for note in printseq:
                line = sep.join(self.notes_data_dict['bb'][note][eventindex:eventindex + interval])
                if result := shared.print_or_crop(line, empty_line, opts["crop_empty"]):
                    data.append(result)
                    not_printed = False
            if not_printed:
                data.append(shared.empty_drums)
            data.append('')
        return data

    # net als print_drums (via aparte samples) ook deze niet geïmplementeerd:
    def prepare_print_drums(self, sample_list):
        """build complete timeline for drumtrack events
        """

    # net als print_drums (via aparte samples) ook deze niet geïmplementeerd:
    def print_drums_full(self, sample_list, printseq):
        """build complete timeline for combined drum instrument events
        """

    def print_all_instruments_full(self, instlist, printseq, opts):
        """output all instrument timelines to the "general" file

        instlist indicates the top-to-bottom sequence of instruments
        printseq indicates the top-to-bottom sequence of drum instruments
        opts indicates how many events per line and whether to print "empty" lines
        """
        data = []
        interval = opts["max_events"]
        instlist = list(instlist) + list(self.druminst)
        for eventindex in range(0, self.total_length, interval):
            for trackname in instlist:  # denk aan volgorde!
                data.append(f'{trackname}:')
                is_drumtrack = trackname in self.druminst
                if is_drumtrack:
                    notes_to_show = list(sorted(self.all_notes[trackname], key=get_druminst_order))
                else:
                    notes_to_show = list(reversed(sorted(self.all_notes[trackname])))
                sep = shared.eventsep(is_drumtrack, opts["short_format"])
                empty = shared.empty[is_drumtrack]
                empty_line = sep.join(interval * [empty])
                if eventindex + interval > self.total_length:
                    empty_line = sep.join((self.total_length - eventindex) * [empty])
                not_printed = True
                for note in notes_to_show:
                    line = sep.join(self.notes_data_dict[trackname][note]
                                    [eventindex:eventindex + interval])
                    if result := shared.print_or_crop(line, empty_line, opts['crop_empty']):
                        data.append(result)
                        not_printed = False
                if not_printed:
                    data.append(f'   {empty}')
                data.append('')

            if 'bb' in self.notes_data_dict:
                data.append('beat-bassline')
                # sep = ''
                sep = shared.eventsep(True, opts["short_format"])
                empty_line = sep.join(interval * [shared.empty_drums])
                if eventindex + interval > self.total_bblength:
                    empty_line = sep.join((self.total_bblength - eventindex) * [shared.empty_drums])
                not_printed = True
                for note in printseq:
                    line = sep.join(self.notes_data_dict['bb'][note]
                                    [eventindex:eventindex + interval])
                if result := shared.print_or_crop(line, empty_line, opts['crop_empty']):
                    data.append(result)
                    not_printed = False
                if not_printed:
                    data.append(f'   {shared.empty_drums}')
                data.append('')

            data.append('')
        return data


def get_druminst_order(x):
    """helper function to determine order of drum instruments

    relies on standard sequence defined in settings
    """
    y = shared.get_inst_name(x + shared.octave_length + shared.note2drums)
    return shared.standard_printseq.index(y)

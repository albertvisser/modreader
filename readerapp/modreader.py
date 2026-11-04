"""ModReaderGui - data processing for classic module format

"""
import sys
import collections
import logging
from readerapp import shared


def log(inp):
    "local definition to allow for picking up module name in message format"
    logging.info(inp)


# de noten kloppen, maar de octaven worden in MilkyTracker 2 hoger weergegeven
# om gelijk te trekken met andere weergaven daarom maar aangepast
noteval = dict(zip([
    int(x) for x in """\
1712 1616 1524 1440 1356 1280 1208 1140 1076 1016  960  906
 856  808  762  720  678  640  604  570  538  508  480  453
 428  404  381  360  339  320  302  285  269  254  240  226
 214  202  190  180  170  160  151  143  135  127  120  113
 107  101   95   90   85   80   75   71   67   63   60   56
""".split()], [
    x.replace('-', ' ') for x in """\
 C-2  C#2  D-2  D#2  E-2  F-2  F#2  G-2  G#2  A-2  A#2  B-2
 C-3  C#3  D-3  D#3  E-3  F-3  F#3  G-3  G#3  A-3  A#3  B-3
 C-4  C#4  D-4  D#4  E-4  F-4  F#4  G-4  G#4  A-4  A#4  B-4
 C-5  C#5  D-5  D#5  E-5  F-5  F#5  G-5  G#5  A-5  A#5  B-5
 C-6  C#6  D-6  D#6  E-6  F-6  F#6  G-6  G#6  A-6  A#6  B-6
""".split()]))
maxpattlen = 64


class ModFile:
    """Main processing class
    """
    def __init__(self, filename):
        self.filename = filename
        with open(filename, 'rb') as _in:
            module_data = self._read_moduledata(_in)
        self.name = module_data["name"]
        self.samples = [(x, y[0]) for x, y in module_data["samples"].items()]
        # zo raken we de sample stats wel kwijt maar is dat erg?
        self.restart = module_data["restart"]
        self.playseq = module_data["playseq"]
        self.playseq_per_inst = collections.defaultdict(list)
        self.highpatt = module_data["highpatt"]
        self.modtype = module_data["modtype"]
        pattern_data, lentab = self._build_pattern_data(module_data['patterns'])
        self.patterns, newlentab = self._reorder_pattern_data(pattern_data, lentab)
        self.pattern_data = {}  # self.patterns na ontdubbelen
        self.lengths = []
        for x in self.playseq:
            self.lengths.extend(newlentab[x])
        self.nondrums = [x[1] for x in self.samples]
        self.drums = []

    def _read_moduledata(self, _in):
        "read the file and return a first result"
        result = {}
        result["name"] = str(_in.read(20), encoding='ascii')
        result['samples'] = {}
        result['patterns'] = {}
        for x in range(31):
            name, stats = get_sample(_in.read(30))
            if name or stats[:2] not in ([0, 0], [1, 0], [1, 0]):
                result["samples"][x] = name, stats
        songlength = ord(_in.read(1))
        result["restart"] = ord(_in.read(1))
        result["playseq"], result["highpatt"] = get_playseq(_in.read(128), songlength)
        result["modtype"] = str(_in.read(4), encoding='ascii')
        if result['modtype'] in ('M.K.', '4CHN', 'FLT4'):
            channelcount = 4
        elif result['modtype'] in ('6CHN',):
            channelcount = 6
        elif result['modtype'] in ('8CHN', 'FLT8'):
            channelcount = 8
        else:
            raise ValueError('Channel count could not be determined')

        for i in range(result['highpatt'] + 1):
            pattern = []
            for j in range(maxpattlen):
                track = []
                for k in range(channelcount):
                    ## self.patterns[x][y].append([x for x in _in.read(4)])
                    track.append(list(_in.read(4)))
                pattern.append(track)
            result["patterns"][i] = pattern
        return result

    def _build_pattern_data(self, track_data):
        data = collections.defaultdict(lambda: collections.defaultdict(list))
        lentab = []
        for pattnum, pattern in track_data.items():
            ## log('pattern: {}'.format(pattnum))
            sample_list = set()
            last_event = False
            for ix, track in enumerate(pattern):
                ## log('  event {}'.format(ix))
                for event in track:
                    ## log('   track {}'.format(track.index(event)))
                    samp, note, effect, _ = get_notedata(event)
                    ## if samp or note or effect:
                        ## log('    notedata: {} {} {}'.format(samp, note, effect))
                    if note:
                        data[samp][pattnum].append((ix, note))
                        sample_list.add(samp)
                    if effect == 13:
                        leng = ix + 1
                        for samp in sample_list:
                            data[samp][pattnum].insert(0, leng)
                        last_event = True
                        break
                if last_event:
                    break
            if not last_event:
                leng = maxpattlen
                for samp in sample_list:
                    data[samp][pattnum].insert(0, leng)
            lentab.append((pattnum, leng))
        return data, lentab

    def _reorder_pattern_data(self, data, lentab):
        newlentab = {}
        result = collections.defaultdict(lambda: collections.defaultdict(list))
        ophogen = 0
        samples = [x for x in data if x]
        for pattnum, pattlen in lentab:
            # bepaal of pattern gesplitst moet worden
            split = pattlen > shared.per_line
            # zo ja, bepaal lengte v/h tweede deel
            if split:
                newlen = pattlen - shared.per_line
            for samp in samples:
                origpatt = data[samp][pattnum][1:]
                if split:
                    newlentab[pattnum] = [shared.per_line, newlen]
                    # splitix = -1
                    # for ix, event in enumerate(origpatt):
                    #     if event[0] >= shared.per_line:
                    #         splitix = ix
                    #         break
                    # if splitix == -1:
                    #     if origpatt:
                    #         # if origpatt[0][0] >= shared.per_line:  # kan niet
                    #         #     origpatt = [(x - shared.per_line, y) for x, y in origpatt]
                    #         origpatt.insert(0, shared.per_line)
                    #         result[samp][pattnum + ophogen] = origpatt
                    # else:
                    #     # oldpatt, newpatt = origpatt[:splitix], origpatt[splitix:]
                    oldpatt = [(x, y) for x, y in origpatt if x < shared.per_line]
                    if oldpatt:
                        oldpatt.insert(0, shared.per_line)
                        result[samp][pattnum + ophogen] = oldpatt
                    newpatt = [(x, y) for x, y in origpatt if x >= shared.per_line]
                    if newpatt:
                        newpatt = [(x - shared.per_line, y) for x, y in newpatt]
                        newpatt.insert(0, newlen)
                        result[samp][pattnum + ophogen + 1] = newpatt
                else:
                    newlentab[pattnum] = [pattlen]
                    if data[samp][pattnum]:
                        result[samp][pattnum + ophogen] = data[samp][pattnum]
            if split:
                ophogen += 1
        return result, newlentab

    def process(self, mainapp, options):  # 43
        """Create output for NoiseTracker/SoundTracker/MadTracker module
        """
        # options = (mainapp.max_events.value(), mainapp.check_nonempty.isChecked())
        # drums = []
        # nondrums = []
        # samples, letters, printseq = mainapp.assigned

        # for num, data in mainapp.samples.items():
        #     if data[0] in samples:
        #         ix = samples.index(data[0])
        #         drums.append((num + 1, letters[ix]))

        # for name in mainapp.list_items(mainapp.list_samples):
        #     ix = {y[0]: x for x, y in mainapp.samples.items()}[name]
        #     nondrums.append((ix + 1, name))

        drums, nondrums, printseq = shared.split_up_instruments(mainapp,
                                                                [x[1] for x in self.samples])
        instruments = self.build_pattern_and_playseq_data(nondrums, drums)
        self.prepare_print_instruments(nondrums)
        self.prepare_print_drums(printseq)
        with open(mainapp.get_general_filename(), "w") as out:
            # if drums:
            #     self.print_general_data(drums, options['continuous'], out)
            # else:
            #     self.print_general_data(full=options['continuous'], _out=out)
            self.print_general_data(instruments, options['continuous'], out)
        if options['single_file']:
            druminst = [(x, y) for x, y in drums if len(y) == 1]
            log(f'calling print_all_instruments_full with args {nondrums} {druminst} {printseq} '
                '{options} {self.get_general_filename()}')
            with open(mainapp.get_general_filename(), 'a') as out:
                # self.print_all_instruments_full(nondrums, druminst, printseq, options, out)
                self.print_all_instruments_full(nondrums, printseq, options, out)
            return []
        if drums:
            with open(mainapp.get_drums_filename(), "w") as out:
                if options['continuous']:
                    self.print_drums_full(printseq, options, out)
                else:
                    self.print_drums(printseq, out)
        for number, name in nondrums:
            with open(mainapp.get_instrument_filename(name), "w") as out:
                if options['continuous']:
                    self.print_instrument_full(number, options, out)
                else:
                    self.print_instrument(number, out)
        return []

    def build_pattern_and_playseq_data(self, nondrums, drums):
        """create dictss containing pattern data per instrument and pattern lists per instruments
        """
        instruments = []
        # self.playseq_per_inst = collections.defaultdict(list)   # is al in __init__ gedefinieerd
        for sampseq, sample in self.samples:
            sample_number, sample_name, is_druminst = shared.add_letter_if_drumsample(sampseq,
                                                                                      sample,
                                                                                      drums)
            # sample_name = sample_data[0]
            # sample_string = ''
            # sample_number = sampseq + 1
            # if sample_list:
            #     for sampnum, sampstr in sample_list:
            #         if sampnum == sample_number:
            #             sample_string = sampstr.join((' (', ')'))
            instruments.append((sample_number, sample_name))
            if not is_druminst:
                self._remove_duplicate_patterns(sample_number)
        if drums:
            self._remove_duplicate_drum_patterns(drums)
        return instruments

    def _remove_duplicate_patterns(self, sampnum):
        """show patterns only once for incontiguous timelines
        """
        renumber = collections.defaultdict(dict)
        pattern_list = []
        # for pattnum, patt in self._pattern_data[sampnum].items():
        for pattnum, patt in self.patterns[sampnum].items():
            try:
                new_pattnum = pattern_list.index(patt) + 1
            except ValueError:
                pattern_list.append(patt)
                new_pattnum = len(pattern_list)
            renumber[pattnum] = new_pattnum
        self.pattern_data[sampnum] = pattern_list
        for seq in self.playseq:
            if seq in renumber:
                self.playseq_per_inst[sampnum].append(renumber[seq])
            else:
                self.playseq_per_inst[sampnum].append(-1)

    def _remove_duplicate_drum_patterns(self, samplist):  # 47
        """show patterns only once for incontiguous timelines
        """
        # breakpoint()
        single_instrument_samples = [x for x, y in samplist if len(y) == 1]
        samp2lett = dict(samplist)
        drumpatterns = collections.defaultdict(lambda: collections.defaultdict(list))
        pattlengths = {}
        for sampnum, sampdata in self.patterns.items():
            if sampnum not in samp2lett:
                continue
            if sampnum in single_instrument_samples:
                samplett = samp2lett[sampnum]
                for pattnum, patt in sampdata.items():
                    drumpatterns[pattnum][samplett] = patt[1:]
                    pattlengths[pattnum] = patt[0]
            else:
                for pattnum, patt in sampdata.items():
                    if pattnum in pattlengths:
                        if patt[0] > pattlengths[pattnum]:
                            pattlengths[pattnum] = patt[0]
                    else:
                        pattlengths[pattnum] = patt[0]
                    for letter in samp2lett[sampnum]:
                        drumpatterns[pattnum][letter].extend(patt[1:])
                        drumpatterns[pattnum][letter].sort()

        for pattnum in drumpatterns:
            drumpatterns[pattnum]['len'] = pattlengths[pattnum]
        renumber = collections.defaultdict(dict)
        pattern_list = []
        for pattnum, patt in drumpatterns.items():
            # try:
            if patt in pattern_list:
                new_pattnum = pattern_list.index(patt) + 1
            # except ValueError:
            else:
                pattern_list.append(dict(patt))
                new_pattnum = len(pattern_list)
            renumber[pattnum] = new_pattnum
        self.pattern_data['drums'] = pattern_list
        for seq in self.playseq:
            if seq in renumber:
                self.playseq_per_inst['drums'].append(renumber[seq])
            else:
                self.playseq_per_inst['drums'].append(-1)

    def prepare_print_drums(self, printseq):
        """build complete timeline for drum instrument events

        sample_list is a list of pattern numbers associated with the instruments
        to print on this event, e.g. ((1, 'b'), (2, 's'), (4, 'bs'), (7, 'bsh'))
        printseq indicates the sequence to print these top to bottom e.g. 'hsb'
        stream is a file-like object to write the output to
        """
        self.all_drum_tracks = collections.defaultdict(list)
        for pattseq, pattnum in enumerate(self.playseq_per_inst['drums']):
            if pattnum == -1:
                pattlen = self.lengths[pattseq]
                for inst in printseq:
                    self.all_drum_tracks[inst].extend([shared.empty_drums] * pattlen)
                continue
            pattern = self.pattern_data['drums'][pattnum - 1]
            for inst in printseq:
                events = [x[0] for x in pattern[inst]]
                for i in range(pattern['len']):
                    to_append = inst if i in events else shared.empty_drums
                    self.all_drum_tracks[inst].append(to_append)

    def prepare_print_instruments(self, sample_list):  # 34
        """build complete timeline for all regular instrument events
        """
        self.all_note_tracks = collections.defaultdict(lambda: collections.defaultdict(list))
        self.all_notes = collections.defaultdict(set)
        # interval, opts["crop_empty"] = opts
        for sample, _ in sample_list:
            pattdict = collections.defaultdict(lambda: collections.defaultdict(list))
            pattdata = self.pattern_data[sample]
            for pattnum, pattern in enumerate(pattdata):
                for item in pattern:
                    try:
                        timing, note = item
                    except TypeError:
                        continue
                    pattdict[pattnum + 1][note].append(timing)
                    self.all_notes[sample].add(note)
            all_notes = list(reversed(sorted(self.all_notes[sample], key=shared.getnotenum)))
            playseq = self.playseq_per_inst[sample]
            for pattseq, pattnum in enumerate(playseq):
                pattlen = self.lengths[pattseq]
                if pattnum == -1:
                    # for note in self.all_notes[sample]:
                    for note in all_notes:
                        self.all_note_tracks[sample][note].extend([shared.empty_note] * pattlen)
                    continue
                pattern = pattdict[pattnum]
                for note in all_notes:
                    events = pattern[note]
                    for i in range(pattlen):
                        to_append = note if i in events else shared.empty_note
                        self.all_note_tracks[sample][note].append(to_append)

    def print_general_data(self, instruments, full=False, _out=sys.stdout):
        """create the "overview" file (sample and pattern lists)

        printseq indicates the sequence to print these top to bottom e.g. 'hsb'
        stream is a file-like object to write the output to
        """
        # if sample_list is None:
        #     sample_list = []
        # drumsamples = [x for x, y in sample_list]
        data = shared.build_header("module", self.filename, self.name.rstrip(chr(0)))

        # instruments = []
        # self.pattern_data = {}
        # self.playseq_per_inst = collections.defaultdict(list)
        # for sampseq, sample_data in self.samples.items():
        #     sample_name = sample_data[0]
        #     sample_string = ''
        #     sample_number = sampseq + 1
        #     if sample_list:
        #         for sampnum, sampstr in sample_list:
        #             if sampnum == sample_number:
        #                 sample_string = sampstr.join((' (', ')'))
        #     instruments.append((sample_number, sample_name + sample_string))
        #     if sample_number not in drumsamples:
        #         self._remove_duplicate_patterns(sample_number)
        # self._remove_duplicate_drum_patterns(sample_list)

        data.extend(shared.build_inst_list(instruments))

        if not full:
            data.extend(shared.build_patt_header())
            for sample_number, sample_name in instruments:
                if sample_number in self.playseq_per_inst:  # not in drumsamples:
                    data.extend(shared.build_patt_list(sample_number, sample_name,
                                                       self.playseq_per_inst[sample_number]))
            if 'drums' in self.playseq_per_inst:
                data.extend(shared.build_patt_list('', 'Drums',
                                                   self.playseq_per_inst['drums']))

        for text in data:
            print(text.rstrip(), file=_out)

    def print_drums(self, printseq, _out=sys.stdout):
        """collect the drum sample events and print them together
        """
        for pattnum, pattern in enumerate(self.pattern_data['drums']):
            pattlen = pattern['len']
            empty_patt = pattlen * shared.empty_drums
            print(shared.patt_start.format(pattnum + 1), file=_out)
            for inst in printseq:
                for key, events in pattern.items():
                    if key != inst:
                        continue
                    events = [x[0] for x in events]
                    printable = ''
                    for i in range(pattlen):
                        new = inst if i in events else shared.empty_drums
                        printable += new
                    if printable != empty_patt:
                        print(f'{shared.line_start}{printable}', file=_out)
                    ## print('', file=_out)
            print('', file=_out)

    def print_instrument(self, sample, _out=sys.stdout):
        """print the events for an instrument as a piano roll

        sample is the number of the sample to print data for
        stream is a file-like object to write the output to
        """
        for pattnum, pattern in enumerate(self.pattern_data[sample]):
            pattlen = pattern.pop(0)
            print(shared.patt_start.format(pattnum + 1), file=_out)  # display starting with 1
            notes = collections.defaultdict(list)
            for timing, note in pattern:
                notes[note].append(timing)
            for notestr in reversed(sorted(list(notes), key=shared.getnotenum)):
                print(shared.line_start, end='', file=_out)
                events = notes[notestr]

                printable = []
                for tick in range(pattlen):
                    next_note = notestr if tick in events else shared.empty_note
                    printable.append(next_note)
                print(' '.join(printable), file=_out)
            print('', file=_out)

    def print_drums_full(self, printseq, opts, _out=sys.stdout):
        """output the drums timeline to a separate file/stream

        printseq indicates the top-to-bottom sequence of instruments
        opts indicates how many events per line and whether to print "empty" lines
        """
        total_length = sum(self.lengths)
        interval = opts["max_events"]
        if opts["short_format"]:
            interval *= 2
        sep = shared.eventsep(True, opts["short_format"])
        empty = sep.join((interval * shared.empty_drums))
        for eventindex in range(0, total_length, interval):
            if eventindex + interval > total_length:
                empty = sep.join(((total_length - eventindex) * shared.empty_drums))
            not_printed = True
            for inst in printseq:
                tracks = self.all_drum_tracks[inst]
                line = sep.join(tracks[eventindex:eventindex + interval])
                if shared.print_or_crop(line, empty, opts['crop_empty'], _out):
                    not_printed = False
                # test_empty_line = all(x == shared.empty_drums for x in
                #                       tracks[eventindex:eventindex + interval])
                # ## if opts["crop_empty"] and (line == empty or not line):
                # if opts["crop_empty"] and (test_empty_line or not line):
                #     pass
                # else:
                #     print(line, file=_out)
                #     not_printed = False
            if not_printed:
                print(shared.empty_drums, file=_out)
            print('', file=_out)

    def print_instrument_full(self, sample, opts, _out=sys.stdout):
        """output an instrument timeline to a separate file/stream

        sample indicates the instrument to process
        opts indicates how many events per line and whether to print "empty" lines
        """
        total_length = sum(self.lengths)
        interval = opts["max_events"]

        if interval == -1:
            interval = total_length
        empty = ' '.join(interval * [shared.empty_note])
        for eventindex in range(0, total_length, interval):
            # if eventindex + interval > total_length:
            #     empty = ' '.join((total_length - eventindex) * [shared.empty_note])
            not_printed = True
            for note in reversed(sorted(self.all_notes[sample], key=shared.getnotenum)):
                tracks = self.all_note_tracks[sample][note]
                line = ' '.join(tracks[eventindex:eventindex + interval])
                if shared.print_or_crop(line, empty, opts['crop_empty'], _out):
                    not_printed = False
                # test_empty_line = all(x == shared.empty_note for x in
                #                       tracks[eventindex:eventindex + interval])
                # if opts["crop_empty"] and (test_empty_line or not line):
                #     pass
                # else:
                #     print(line, file=_out)
                #     not_printed = False
            if not_printed:
                print(shared.empty_note, file=_out)
            print('', file=_out)

    # def print_all_instruments_full(self, instlist, druminst, drumseq, opts, stream=sys.stdout):
    def print_all_instruments_full(self, instlist, drumseq, opts, stream=sys.stdout):
        """output all instrument timelines to the "general" file

        instlist indicates the top-to-bottom sequence of instruments
        drumseq indicates the top-to-bottom sequence of drum instruments
        opts indicates how many events per line and whether to print "empty" lines
        """

        total_length = sum(self.lengths)
        interval = opts["max_events"]
        #  inst_dict = {y:x for x, y in inst_list}
        #  instlist = [(inst_dict[y], y) for x, y in instlist_old]
        empty_drum_event = shared.empty_drums
        drumsep = shared.eventsep(True, opts["short_format"])

        for eventindex in range(0, total_length, interval):

            sep = ' '
            # empty = interval * [shared.empty_note]
            empty = ' '.join(interval * [shared.empty_note])
            # if eventindex + interval > total_length:
            #     empty = sep.join((total_length - eventindex) * [shared.empty_note])
            for sample, instname in instlist:

                print(f'{instname}:', file=stream)
                not_printed = True
                for note in reversed(sorted(self.all_notes[sample], key=shared.getnotenum)):
                    tracks = self.all_note_tracks[sample][note]
                    line = sep.join(tracks[eventindex:eventindex + interval])
                    if shared.print_or_crop(line, empty, opts['crop_empty'], stream):
                        not_printed = False
                if not_printed:
                    print('  ', shared.empty_note, file=stream)
                print('', file=stream)

            empty = drumsep.join((interval * shared.empty_drums))
            if eventindex + interval > total_length:
                empty = drumsep.join((total_length - eventindex) * shared.empty_drums)
            print('drums:', file=stream)
            not_printed = True
            # als ik dit vervang door het daaropvolgende heb ik geen druminst in de aanroep nodig
            # maar doet het hetzelfde (geeft het dezelfde volgorde) ?
            # for _, instlett in sorted(druminst, key=lambda x: drumseq.index(x[1])):
            #     tracks = self.all_drum_tracks[instlett]
            #     line = sep.join(tracks[eventindex:eventindex + interval])
            for inst in drumseq:
                line = drumsep.join(self.all_drum_tracks[inst][eventindex:eventindex + interval])
                if shared.print_or_crop(line, empty, opts['crop_empty'], stream):
                    not_printed = False
            if not_printed:
                print('  ', empty_drum_event, file=stream)
            print('', file=stream)

        print('', file=stream)


def get_sample(data):
    """return data read from file as sample info
    """
    name = ''
    for bytechar in data[:22]:
        if int(bytechar) > 0:
            name += chr(bytechar)
    stats = [int(x) for x in data[22:]]
    return name, stats


def get_playseq(data, length):
    """return data read from file as a list of pattern numbers

    also return highest pattern number
    """
    result = []
    highpatt = 0
    for bytechar in data[:length]:
        test = int(bytechar)
        result.append(test)
        highpatt = max(test, highpatt)
    return result, highpatt


def get_notedata(data):
    """return data read from file as note event information
    """
    sampnum = data[0] & 0xF0
    sampnum += data[2] >> 4
    period = data[0] & 0x0F
    period *= 256
    period += data[1]
    note = noteval[period] if period else 0
    effectnum = data[2] & 0x0F
    effectparm = data[3]
    return sampnum, note, effectnum, effectparm

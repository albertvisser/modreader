"""ModReaderGui - data processing for eXtended Module format
"""
import sys
import struct
import collections
import contextlib
import logging
from readerapp import shared


def log(inp):
    "local definition to allow for picking up module name in message format"
    logging.info(inp)


class ExtModule:
    """Main processing class
    """
    def __init__(self, filename):
        self.filename = filename
        self.instruments = {}           # wordt in read opgebouwd
        self.pattern_lengths = []       # wordt in build_pattern_and_playseq_data opgebouwd
        self.patterns_per_inst = {}     # wordt in build_pattern_and_playseq_data opgebouwd
        self.playseq_per_inst = collections.defaultdict(list)      # deze ook
        with open(self.filename, 'rb') as _xm:
            initial_pattern_list, original_pattern_map, raw_pattern_data = self.read(_xm)

        self.pattern_map, renumber = self._reorder_patterns(original_pattern_map, raw_pattern_data)

        self.pattern_list = []
        for patt in initial_pattern_list:
            self.pattern_list.extend(renumber[patt])

        self.pattern_data, sampledata_found = self._remap_patterns(raw_pattern_data,
                                                                   self.pattern_map)
        # self.initial_patterns = {}
        # for pattnum, pattdata in sorted(self._pattern_data.items()):
        #     for instdata in pattdata.values():
        #         if instdata['len']:
        #             pattlen = instdata['len']
        #             break
        #     self.initial_patterns[pattnum] = pattlen
        # hier lijkt verder niks mee gedaan te worden...

        self.samplenames = []
        for ix, sample in self.instruments.items():
            samp = sample[0]
            if sampledata_found[ix]:
                self.samplenames.append((ix, samp))
        self.nondrums = [x[1] for x in self.samplenames]
        self.drums = []

    def _reorder_patterns(self, original_pattern_map, raw_pattern_data):
        """assign sequence numbers to the patterns extracted from memory
        """
        oldpattnum, newpattnum = -1, 0
        pattern_map = {}
        renumber = collections.defaultdict(list)
        for pattstart in sorted(raw_pattern_data):
            with contextlib.suppress(KeyError):
                oldpattnum = original_pattern_map[pattstart]
            newpattnum += 1
            renumber[oldpattnum].append(newpattnum)
            pattern_map[pattstart] = newpattnum
        return pattern_map, renumber

    def _remap_patterns(self, raw_pattern_data, pattern_map):
        """transform sequential ordering of events: map them to instruments and notes
        """
        pattern_data = collections.defaultdict(lambda: collections.defaultdict(
            lambda: collections.defaultdict(list)))
        sampledata_found = collections.defaultdict(lambda: False)
        for pattstart, pattdata in raw_pattern_data.items():
            pattnum = pattern_map[pattstart]
            pattlen = len(pattdata)
            if pattlen == 0:
                pattern_data[pattnum][0][0] = []
                pattern_data[pattnum][0]['len'] = pattlen
                continue
            for lineno, line in enumerate(pattdata):
                for event in line:
                    note, inst = event[:2]
                    if note or inst:
                        sampledata_found[inst] = True
                        pattern_data[pattnum][inst][note].append(lineno)
                        pattern_data[pattnum][inst]['len'] = pattlen
            if pattnum not in pattern_data:
                pattern_data[pattnum][0][0] = []
                pattern_data[pattnum][0]['len'] = pattlen
        return pattern_data, sampledata_found

    def read(self, _xm):
        """read the file via structures into an internal data collection

        instead of repositioning while reading, why not read the entire file first
        and then (re)position in memory?
        """
        header_size, module_stats, pattern_table = self._read_module_header(_xm)
        channel_count, pattern_count, instr_count = module_stats
        raw_pattern_list = pattern_table[:self.songlen]

        raw_pattern_map = {}
        raw_pattern_data = {}
        pattstart = header_size + 60
        for pattnum in range(pattern_count):
            _xm.seek(pattstart)        # position at start of pattern header
            pattsize, _, rows, data_size = struct.unpack('<LBHH', _xm.read(9))
            # log(f'pattern {pattnum} at {hex(pattstart)}; {pattsize=} {rows=} {data_size=}')
            orig_pattstart = pattstart
            pattstart += pattsize
            raw_pattern_map[pattstart] = pattnum
            _xm.seek(pattstart)     # position at start of pattern data
            pattdata = []
            if data_size > 0:
                for rownum in range(rows):
                    if rownum and rownum % shared.max_lines == 0:
                        raw_pattern_data[pattstart] = pattdata
                        pattstart = _xm.tell()
                        pattdata = []
                    rowdata = []
                    endpattern = False
                    for _ in range(channel_count):
                        row_data, endpattern = self._decode_next_event(_xm)
                        rowdata.append(row_data)
                    pattdata.append(rowdata)
                    if endpattern:
                        break
            raw_pattern_data[pattstart] = pattdata
            pattstart = orig_pattstart + pattsize + data_size     # calculate next pattern start

        inst_start = pattstart
        for instnum in range(instr_count):
            inst_size, sampcount, samp_hdr_size = self._read_instrument_data(_xm, instnum,
                                                                             inst_start)
            _xm.seek(inst_start + inst_size)
            inst_start += inst_size
            samples, total_samp_size = self._read_sample_info(_xm, sampcount, samp_hdr_size)
            inst_start += total_samp_size
            if not self.instruments[instnum + 1][0]:
                self.instruments[instnum + 1][0] = samples[0][0].split('.')[0]
            self.instruments[instnum + 1].append(samples)
        return raw_pattern_list, raw_pattern_map, raw_pattern_data

    def _read_module_header(self, _xm):
        """read the first part of the module and save parts of it into several variables
        """
        read_string(_xm, 17)                # module id
        read_string(_xm, 20)                # module name
        struct.unpack('B', _xm.read(1))     # standard
        read_string(_xm, 20)                # tracker name
        struct.unpack('BB', _xm.read(2))    # tracker version
        xm_header = struct.unpack('<L8H', _xm.read(20))
        header_size, self.songlen = xm_header[:2]
        module_stats = xm_header[3:6]
        pattern_table = struct.unpack('256B', _xm.read(256))
        return header_size, module_stats, pattern_table

    def _decode_next_event(self, _xm):
        """analyze a note event and return a number of key values
        """
        start_byte = struct.unpack('B', _xm.read(1))[0]
        compressed = start_byte & 0x80
        note = inst = vol = eff = parm = 0
        if not compressed:
            note = start_byte
        elif start_byte & 0x01:
            note = struct.unpack('B', _xm.read(1))[0]
        if not compressed or start_byte & 0x02:
            inst = struct.unpack('B', _xm.read(1))[0]
        if not compressed or start_byte & 0x04:
            vol = struct.unpack('B', _xm.read(1))[0]
        if not compressed or start_byte & 0x08:
            eff = struct.unpack('B', _xm.read(1))[0]
        if not compressed or start_byte & 0x10:
            parm = struct.unpack('B', _xm.read(1))[0]
        return (note, inst, vol, eff, parm), eff == 13

    def _read_instrument_data(self, _xm, instnum, inst_start):
        _xm.seek(inst_start)
        inst_size = struct.unpack('<L', _xm.read(4))[0]     # bv 0x00000107
        inst_name = read_string(_xm, 22)                    # bv ElecBass
        _ = struct.unpack('B', _xm.read(1))[0]      # inst_type, bv 0xCF
        sampcount = struct.unpack('<H', _xm.read(2))[0]     # bv 0x0001
        samp_hdr_size = struct.unpack('<L', _xm.read(4))[0]  # bv. 0x00000028
        self.instruments[instnum + 1] = [inst_name, inst_start]
        return inst_size, sampcount, samp_hdr_size

    def _read_sample_info(self, _xm, sampcount, samp_hdr_size):
        total_samp_size = 0
        samples = []
        for _ in range(sampcount):
            test = _xm.read(18)
            samp_header = struct.unpack('<LLLBBBBBB', test)
            samp_name = read_string(_xm, 22)
            samp_leng = samp_header[0]
            samples.append((samp_name, samp_leng))
            total_samp_size += samp_hdr_size + samp_leng
        return samples, total_samp_size

    def process(self, mainapp, options):
        """create output for eXtended Module
        """
        # drums = []
        # nondrums = []
        # samples, letters, printseq = mainapp.assigned
        # # samples_2 = [mainapp.list_samples.item(x).text().split()[0] for x in range(
        # #     len(mainapp.list_samples))]
        # samples_2 = mainapp.list_items(mainapp.list_samples)

        # for num, name in enumerate(self.samplenames):
        #     name = name[1]
        #     if name in samples:
        #         ix = samples.index(name)
        #         drums.append((num + 1, letters[ix]))
        #     elif name in samples_2:
        #         ix = samples_2.index(name)
        #         nondrums.append((num + 1, name))

        drums, nondrums, printseq = shared.split_up_instruments(mainapp,
                                                                [x[1] for x in self.samplenames])
        instruments, warnings = self.build_pattern_and_playseq_data(nondrums, drums)
        self.prepare_print_instruments(nondrums)
        self.prepare_print_drums(printseq)
        with open(mainapp.get_general_filename(), "w") as out:
            # if drums:
            #     self.print_general_data(drums, options['continuous'], out)
            # else:
            #     self.print_general_data(full=options['continuous'], _out=out)
            self.print_general_data(instruments, warnings, options['continuous'], out)
        if options['single_file']:
            # nondrums = [(x + 1, y) for x, y in enumerate(mainapp.list_items(mainapp.list_samples))]
            # geen drums?? was al bepaald en nondrums nu ook
            with open(mainapp.get_general_filename(), 'a') as _out:
                self.print_all_instruments_full(nondrums, printseq, options, _out)
            return []
        if drums:
            with open(mainapp.get_drums_filename(), "w") as out:
                if options['continuous']:
                    ## self.print_drums_full(drums, printseq, options, out)
                    self.print_drums_full(printseq, options, out)
                else:
                    ## self.print_drums(drums, printseq, out)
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
        # self.playseq_per_inst = collections.defaultdict(list)  -- is al in __init__ gedefinieerd
        for sampseq, sample in self.samplenames:
            sample_number, sample_name, is_druminst = shared.add_letter_if_drumsample(sampseq - 1,
                                                                                      sample,
                                                                                      drums)
            # sample_name = sample[1]
            # sample_string = ''
            # sample_number = sampseq + 1
            # for sampnum, sampstr in sample_list:
            #     if sampnum == sample_number:
            #         sample_string = sampstr.join((' (', ')'))
            # instruments.append((sample_number, sample_name + sample_string))
            instruments.append((sample_number, sample_name))
            # if sample_number not in drumsamples:
            if not is_druminst:
                self._remove_duplicate_patterns(sample_number)
        if drums:
            self._remove_duplicate_drum_patterns(
                # self._extend_drumpatterns_from_multi_instrument_pattern_data(
                #     self._init_drumpatterns_from_single_instrument_pattern_data(drums)))
                self._reorg_drumpatterns(drums))
        self.pattern_lengths, warnings = self._get_pattlens_from_playseqs()
        # for warn in warnings:
        #     print(warn, file=_out)
        # self.full_length = sum(x for x in self.pattern_lengths)
        return instruments, warnings

    def _remove_duplicate_patterns(self, sampnum):
        """show patterns only once for incontiguous timelines
        """
        renumber = {}
        pattern_list = []
        ## newsampnum = self.instruments[sampnum][0]
        for pattnum, data in self.pattern_data.items():
            for sampno, patt in data.items():
                if sampno != sampnum:
                    continue
                try:
                    new_pattnum = pattern_list.index(patt) + 1
                except ValueError:
                    pattern_list.append(patt)
                    new_pattnum = len(pattern_list)
                renumber[pattnum] = new_pattnum
        self.patterns_per_inst[sampnum] = pattern_list
        for seq in self.pattern_list:
            if seq in renumber:
                self.playseq_per_inst[sampnum].append(renumber[seq])
            else:
                self.playseq_per_inst[sampnum].append(-1)

    def _remove_duplicate_drum_patterns(self, drumpatterns):
        """show patterns only once for incontiguous timelines

        sample_list is a list of pattern numbers associated with the instruments
        to print on this event, e.g. ((1, 'b'), (2, 's'), (4, 'bs'), (7, 'bsh'))
        """
        renumber = {}
        pattern_list = []
        for pattnum, patt in drumpatterns.items():
            lengths = [x[1] for x in patt['len']]
            if max(lengths) != lengths[0] or min(lengths) != lengths[0]:
                print(f'ongelijke lengtes in pattern {pattnum}: {lengths}; de eerste is gebruikt')
            patt['len'] = lengths[0]

            try:
                new_pattnum = pattern_list.index(patt) + 1
            except ValueError:
                pattern_list.append(patt)
                new_pattnum = len(pattern_list)
            renumber[pattnum] = new_pattnum
        self.patterns_per_inst['drums'] = pattern_list
        for seq in self.pattern_list:
            if seq in renumber:
                self.playseq_per_inst['drums'].append(renumber[seq])
            else:
                self.playseq_per_inst['drums'].append(-1)

    # def _init_drumpatterns_from_single_instrument_pattern_data(self, samplist):
    def _reorg_drumpatterns(self, samplist):
        """reorder patterns ordered by sample to ordered by sample number
        and split events for multi-instrument samples into events per separate sample
        """
        inst2samp = {x: y[0] for x, y in enumerate(self.samplenames)}
        single_instrument_samples = [inst2samp[x - 1] for x, y in samplist
                                     if len(y) == 1]
        samp2lett = {inst2samp[x - 1]: y for x, y in samplist}
        drumpatterns = collections.defaultdict(lambda: collections.defaultdict(list))
        for pattnum, data in self.pattern_data.items():
            for sampnum, patt in data.items():
                if sampnum not in single_instrument_samples:
                    continue
                samplett = samp2lett[sampnum]
                drumpatterns[pattnum]['len'].append((samplett, patt['len']))
                drumpatterns[pattnum][samplett] = [y for x, y in patt.items() if x != 'len'][0]
    #     return drumpatterns

    # def _extend_drumpatterns_from_multi_instrument_pattern_data(self, drumpatterns):
        for pattnum, data in self.pattern_data.items():
            for sampnum, patt in data.items():
                if sampnum in single_instrument_samples or sampnum not in samp2lett:
                    continue
                for letter in samp2lett[sampnum]:
                    drumpatterns[pattnum]['len'].append((letter, patt['len']))
                    drumpatterns[pattnum][letter].extend([y for x, y in patt.items()
                                                          if x != 'len'][0])
                    drumpatterns[pattnum][letter].sort()
        return drumpatterns

    def _get_pattlens_from_playseqs(self):
        """ pattern lengtes voor alle playseqs aanvullen
        """
        warnings = []
        maxlen = max(len(x) for x in self.playseq_per_inst.values())
        if maxlen != min(len(x) for x in self.playseq_per_inst.values()):
            warnings.append('Alarm! Niet alle tracks hebben evenveel pattern events')
        pattlens = [0] * (maxlen)
        for sampnum, playseq in self.playseq_per_inst.items():
            for ix, pattnum in enumerate(playseq):
                if pattnum != -1:
                    pattlen = self.patterns_per_inst[sampnum][pattnum - 1]['len']
                    if pattlens[ix] == 0:
                        pattlens[ix] = pattlen
                    elif pattlens[ix] != pattlen:
                        warnings.append(f'Alarm! Verschillende lengtes voor pattern event {ix}')
        return pattlens, warnings

    def prepare_print_drums(self, printseq):
        """build complete timeline for drum instrument events
        """
        self.all_drum_events = collections.defaultdict(list)
        # print(self.initial_patterns, file=_out)
        for pattseq, pattnum in enumerate(self.playseq_per_inst['drums']):
            pattlen = self.pattern_lengths[pattseq]
            initial_patt = pattlen * [shared.empty_drums]
            for inst in printseq:
                pattdata = initial_patt[:]
                if pattnum > -1:
                    for event in range(pattlen):
                        if event in self.patterns_per_inst['drums'][pattnum - 1][inst]:
                            pattdata[event] = inst
                self.all_drum_events[inst].extend(pattdata)

    def prepare_print_instruments(self, samplist):
        """build complete timeline for all regular instrument events
        """
        self.all_note_tracks = collections.defaultdict(
            lambda: collections.defaultdict(list))
        self.all_notes = collections.defaultdict(set)
        for sample, _ in samplist:  # sampname
            for pattern in self.patterns_per_inst[sample]:
                self.all_notes[sample].update(pattern.keys())
            self.all_notes[sample].discard('len')
            # self.all_notes[sample] = list(reversed(sorted(self.all_notes[sample])))
            self.all_notes[sample] = set(reversed(sorted(self.all_notes[sample])))

            for pattseq, pattnum in enumerate(self.playseq_per_inst[sample]):
                pattlen = self.pattern_lengths[pattseq]
                if pattnum == -1:
                    for note in self.all_notes[sample]:
                        self.all_note_tracks[sample][note].extend([shared.empty_note] * pattlen)
                    continue
                pattern = self.patterns_per_inst[sample][pattnum - 1]

                for note in self.all_notes[sample]:
                    if note not in pattern:
                        continue
                    events = pattern[note]
                    for i in range(pattlen):
                        if i in events:
                            to_append = shared.get_note_name(note - 1)
                            # was: note + shared.octave_length - 1)
                        else:
                            to_append = shared.empty_note
                        self.all_note_tracks[sample][note].append(to_append)

    def print_general_data(self, instruments, warnings, full=False, out=sys.stdout):
        """create the "overview" file (sample and pattern lists)
        """
        # if sample_list is None:
        #     sample_list = []
        # drumsamples = [x for x, y in sample_list]
        data = shared.build_header("module", self.filename)

        # instruments = []
        # self.playseq_per_inst = collections.defaultdict(list)
        # for sampseq, sample in enumerate(self.samplenames):
        #     sample_number, sample_string, is_druminst = shared.add_letter_if_drumsample(sampseq,
        #                                                                                 sample,
        #                                                                                 drums)
        #     # sample_name = sample[1]
        #     # sample_string = ''
        #     # sample_number = sampseq + 1
        #     # for sampnum, sampstr in sample_list:
        #     #     if sampnum == sample_number:
        #     #         sample_string = sampstr.join((' (', ')'))
        #     # instruments.append((sample_number, sample_name + sample_string))
        #     instruments.append((sample_number, sample_name))
        #     # if sample_number not in drumsamples:
        #     if is_druminst:
        #         self._remove_duplicate_patterns(sample_number)
        # if drumsamples:
        #     self._remove_duplicate_drum_patterns(
        #         self._extend_drumpatterns_from_multi_instrument_pattern_data(
        #             self._init_drumpatterns_from_single_instrument_pattern_data(sample_list)))
        data.extend(shared.build_inst_list(instruments))
        data.extend(warnings)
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
            print(text.rstrip(), file=out)

    def print_drums(self, printseq, out=sys.stdout):
        """collect the drum sample events and print them together

        printseq indicates the sequence to print these top to bottom e.g. 'hsb'
        stream is a file-like object to write the output to
        """
        for pattnum, pattern in enumerate(self.patterns_per_inst['drums']):
            print(shared.patt_start.format(pattnum + 1), file=out)
            pattlen = pattern.pop('len')
            for inst in printseq:
                for key, events in pattern.items():
                    if key == inst and events:
                        print(shared.line_start, end='', file=out)
                        for i in range(pattlen):
                            printable = inst if i in events else shared.empty_drums
                            print(printable, end='', file=out)
                        print('', file=out)
            print('', file=out)

    def print_instrument(self, sample, out=sys.stdout):
        """print the events for an instrument as a piano roll

        sample is the number of the sample to print data for
        stream is a file-like object to write the output to
        """
        for pattnum, pattern in enumerate(self.patterns_per_inst[sample]):
            print(shared.patt_start.format(pattnum + 1), file=out)
            pattlen = pattern.pop('len')
            for note in reversed(sorted(list(pattern))):
                events = pattern[note]
                if events:
                    print(shared.line_start, end='', file=out)
                    printable = []
                    for tick in range(pattlen):
                        if tick in events:
                            corr = int(note) - 1    # comparability
                            next_note = shared.get_note_name(corr)
                        else:
                            next_note = shared.empty_note
                        printable.append(next_note)
                    print(' '.join(printable), file=out)
            print('', file=out)

    def print_drums_full(self, printseq, opts, out=sys.stdout):
        """output the drums timeline to a separate file/stream

        printseq indicates the top-to-bottom sequence of instruments
        """
        interval = opts["max_events"]
        if opts["short_format"]:
            interval *= 2
        sep = shared.eventsep(True, opts["short_format"])
        empty = sep.join((interval * shared.empty_drums))
        full_length = sum(x for x in self.pattern_lengths)
        for eventindex in range(0, full_length, interval):
            if eventindex + interval > full_length:  # alleen voor het laatste pattern
                empty = sep.join(((full_length - eventindex) * shared.empty_drums))
            not_printed = True
            for inst in printseq:
                line = sep.join(self.all_drum_events[inst][eventindex:eventindex + interval])
                if shared.print_or_crop(line, empty, opts["crop_empty"], out):
                    not_printed = False
            if not_printed:
                print(shared.empty_drums, file=out)
            print('', file=out)

    def print_instrument_full(self, sample, opts, out=sys.stdout):
        """output an instrument timeline to a separate file/stream

        trackno indicates the instrument to process
        """
        interval = opts["max_events"]
        sep = ' '  # shared.eventsep(False, opts["short_format"])
        empty = sep.join(interval * [shared.empty_note])

        full_length = sum(x for x in self.pattern_lengths)
        for eventindex in range(0, full_length, interval):
            if eventindex + interval > full_length:
                empty = sep.join((full_length - eventindex) * [shared.empty_note])
            not_printed = True
            for note in self.all_notes[sample]:
                line = sep.join(self.all_note_tracks[sample][note][eventindex:eventindex + interval])
                if shared.print_or_crop(line, empty, opts["crop_empty"], out):
                    not_printed = False
            if not_printed:
                print(shared.empty_note, file=out)
            print('', file=out)

    def print_all_instruments_full(self, samplist, printseq, opts, out=sys.stdout):
        """output all instrument timelines to the "general" file

        samplist indicates the top-to-bottom sequence of instruments
        printseq indicates the top-to-bottom sequence of drum instruments
        opts indicates how many events per line and whether to print "empty" lines
        """
        interval = opts["max_events"]
        inst2sam = {y: x for x, y in self.samplenames}

        full_length = sum(x for x in self.pattern_lengths)
        for eventindex in range(0, full_length, interval):
            sep = shared.eventsep(False, opts["short_format"])
            empty = sep.join(interval * [shared.empty_note])
            if eventindex + interval > full_length:
                empty = sep.join((full_length - eventindex) * [shared.empty_note])
            for _, sampname in samplist:
                print(f'{sampname}:', file=out)
                sample = inst2sam[sampname]
                not_printed = True
                for note in self.all_notes[sample]:
                    line = sep.join(
                        self.all_note_tracks[sample][note][eventindex:eventindex + interval])
                    if shared.print_or_crop(line, empty, opts["crop_empty"], out):
                        not_printed = False
                if not_printed:
                    print('  ', shared.empty_note, file=out)
                print('', file=out)

            sep = shared.eventsep(True, opts["short_format"])
            empty = sep.join(interval * [shared.empty_drums])
            if eventindex + interval > full_length:
                empty = sep.join((full_length - eventindex) * [shared.empty_drums])
            print('drums:', file=out)
            not_printed = True
            for inst in printseq:
                line = sep.join(self.all_drum_events[inst][eventindex:eventindex + interval])
                if shared.print_or_crop(line, empty, opts["crop_empty"], out):
                    not_printed = False
            if not_printed:
                print('  ', shared.empty_drums, file=out)
            print('', file=out)

        print('', file=out)


def get_note_name(inp):
    """translate note number to note name

    adapted octave to be comparable to other types
    """
    if inp == 0:
        return shared.empty_note
    return shared.get_note_name(inp)


def read_string(stream, length):
    """read data from the file and return as a text string
    """
    text = struct.unpack(f'{length}s', stream.read(length))
    try:
        result = str(text[0], encoding='utf-8')
    except UnicodeDecodeError:
        result = str(text[0], encoding='latin-1')
    return result.rstrip('\x00')

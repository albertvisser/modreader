"""shared stuff for ModReader data processing modules
"""
## import os.path
import pathlib
import configparser

options = configparser.ConfigParser()
options.optionxform = lambda x: x
optionsfile = pathlib.Path(__file__).parents[1] / 'options.ini'
options.read(str(optionsfile))
standard_printseq = options['general']['printseq']
gm_drums = [(y, x) for x, y in options['gm_drums'].items()]
samp2other = dict(options['samp2lett'])
known_files = []
for item in options['general']['known_files'].split():
    known_files.extend([item, item.upper()])
basedir = pathlib.Path(options['general']['basedir']).expanduser()
location = pathlib.Path(options['general']['location']).expanduser()
notenames = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
max_lines = per_line = 32
octave_length = 12
drum_channel = 10  # standard drums channel
note2drums = -35   # correction to calculate drum instrument for note
# note that the following just happen to have the same value but mean something different
timing_unit = 12
tick_factor = 32
time_unit = timing_unit * tick_factor
patt_start = 'pattern {:>2}:'
line_start = '            '
empty_note = '...'
empty_drums = '.'
sep_long = '   '
sep = {True: '', False: ' '}
empty = {True: empty_drums, False: empty_note}


def eventsep(is_drumtrack, short_format):
    "return the correct event separator for a give track type"
    if is_drumtrack and not short_format:
        return sep_long
    return sep[is_drumtrack]


def build_header(filetype, filename, text=''):
    """return standard header for "general" file
    """
    title = f"Details of {filetype} {filename}"
    result = [title, '=' * len(title), '']
    if text:
        result.append(f"Description: {text}")
    else:
        result.append("No description available")
    result.extend(['', ''])
    return result


def build_inst_list(item_list, first_line=''):
    """return instrument list in standard format
    """
    if first_line == '':
        first_line = "Instruments:"
    result = [first_line, '']
    for ix, item in item_list:
        result.append(f"        {ix:>2} {item}")
    result.append('')
    return result


def build_patt_header(text=''):
    """return standard header for pattern
    """
    if text == '':
        text = 'Patterns per instrument:'
    return [text, '']


def build_patt_list(seq, text, item_list):
    """return pattern list in standard format
    """
    result = [f"    {seq:>2} {text}", ''] if text else []
    printable = []
    pattline_start = "         "
    for ix, item in enumerate(item_list):
        if ix % 8 == 0:
            if printable:
                result.append(''.join(printable))
            printable = [pattline_start]
        if item == -1:
            printable.append(" . ")
        else:
            printable.append(f"{item:>2} ")
    if printable != [pattline_start]:
        result.append(''.join(printable))
    result.append('')
    return result


def split_up_instruments(mainapp, samplenames):
    """split the sample list into instruments and drum instruments and return these
    along with the sequence in which to print the drum instruments (from top to bottom)
    """
    samples, letters, printseq = mainapp.assigned
    sample_list = mainapp.list_items(mainapp.list_samples)
    drums = []
    nondrums = []
    # houdt geen rekening met volgorde van printseq dus moet later gecompenseerd worden?
    # ja dat gebeurt in prepare_print_drums waar de drumpatterns in elkaar geknutseld wordden
    # dat moet sowieso dus niet nodig om de volgorde hier al vast te leggen
    for num, name in enumerate(samplenames):
        if name in samples:
            ix = samples.index(name)
            drums.append((num + 1, letters[ix]))
    # om de juiste volgorde aan te houden kan dit niet in de lus over samplenames
    # (zoals in de oude versie van xmreader)
    for name in sample_list:
        ix = samplenames.index(name)
        nondrums.append((ix + 1, name))
    return drums, nondrums, printseq


def add_letter_if_drumsample(sampseq, sample, drums):
    """correct the sample number and in case of a drumsample add the assigned letteri(s) to the name
    return these witn an indication that it is a drumsample or not
    """
    is_druminst = False
    sample_name = sample
    sample_number = sampseq + 1     # start met 1 ipv 0
    if drums:
        for sampnum, sampstr in drums:
            if sampnum == sample_number:
                sample_name = f'{sample} ({sampstr})'
                is_druminst = True
    # print(f'in add_letter_if_drumsample: {sample_number=}, {sample_name=}, {sample_string=}')
    return sample_number, sample_name, is_druminst


# def analyze_pitch_rpp(pitch, is_drumtrack):
#     """try to get a printable version of pitch
#     """
#     if is_drumtrack:
#         notestr = shared.get_inst_name(key + shared.note2drums)
#         if notestr == '?':
#             name = shared.gm_drums[key + shared.note2drums][1]
#             unlettered.add(f'no letter yet for `{name}`')
#         else:
#             key = shared.standard_printseq.index(notestr)
#     else:
#         notestr = shared.get_note_name(key)     # (was - 12)


def analyze_pitch(pitch, is_drumtrack):
    """try to get a printable version of pitch
    """
    notestr = key = message = ''
    if is_drumtrack:
        notestr = get_inst_name(pitch + note2drums)
        if notestr == '?':
            message = f'no letter found for `{gm_drums[pitch + note2drums][1]}`'
        else:
            try:
                key = standard_printseq.index(notestr)
            except ValueError:
                message = f'{notestr} not in standard printseq {standard_printseq}'
    else:
        notestr = get_note_name(pitch)
        key = pitch
    return notestr, key, message


def get_note_name(inp):
    """translate note number to note name
    """
    octave, noteval = divmod(inp, octave_length)
    return notenames[noteval].ljust(2) + str(octave)


def getnotenum(x):
    """translate note name to note number
    """
    octave = octave_length * int(x[2])
    seq = notenames.index(x[:2].strip())
    return octave + seq


def get_inst_name(inp):
    """translate note number to drum instrument name
    assumes standard drumkit mapping
    """
    try:
        return gm_drums[inp][0]
    except IndexError:
        return ' '


def print_or_crop(line, empty, crop, _out):
    """print a line; if requested empty lines are reduced to a short version
    """
    printed = False
    if crop and (line == empty or not line):
        pass
    else:
        print('  ', line, file=_out)
        printed = True
    return printed

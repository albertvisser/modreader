"""provide gui routines for the main program based on the chosen toolkit
"""
from .toolkit import toolkit
if toolkit == 'qt':
    from .qtgui import ReaderGui
elif toolkit == 'tk':
    from .tkgui import ReaderGui
else:
    raise ValueError('Unsupported GUI toolkit ({toolkit}), valid choices are qt and tk')

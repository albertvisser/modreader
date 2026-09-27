from .toolkit import toolkit
if toolkit == 'qt':
    from .qtgui import ReaderGui
else:
    raise ValueError('Unsupported GUI toolkit')

# The time and a sleep on iOS and Android are Python's own, as kivy2x has
# them.
#
# Kivy 2.3.x asks the C library for both on all that is not Windows, and for
# the time by the number Linux has for its clock. iOS has no clock of that
# number: `import kivy.clock` raised there.
from py_patcher import *  # type: ignore

try:
    ...
    if platform in ('win32', 'cygwin'):
        ...
    elif platform in ('android', 'ios'):
        @add
        def _usleep(microseconds, obj=None):
            time.sleep(microseconds / 1000000.)
except (OSError, ImportError, AttributeError):
    ...

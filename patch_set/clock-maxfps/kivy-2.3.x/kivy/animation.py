'''An animation moves from its first frame on, as in Kivy 3.

The first update of an animation took its time to be 0: nothing moved, and no
frame was drawn. That went by unseen while the clock ran faster than the
display. With a clock that keeps to maxfps it takes a refresh of the display,
and the frame before it stays on the screen for two: at the start of every
animation, of every step of a sequence and of every screen transition.

This is https://github.com/kivy/kivy/pull/9547, commit e4c666c7 of Kivy's
master, which the change of the clock is not to be used without.
'''
from py_patcher import *  # type: ignore


@merge
class Animation:

    @modify
    def _initialize():
        # The first update advances by at most one regular frame, so a slow
        # frame right after start() doesn't skip into the animation; 1 / 60
        # covers start() being called in an unusually short frame.
        insert_after(
            "'time': None",
            "'first_step': max(self._step, Clock.frametime, 1 / 60.)")

    @modify
    def _update():
        replace("anim['time'] = 0.",
                "anim['time'] = min(dt, anim['first_step'])")

'''The clock keeps to maxfps, as in Kivy 3.

idle() stopped sleeping 0.8 to 1.8 clock resolutions before a frame was due
and never slept off the rest: at maxfps = 60 the loop ran at about 80 fps
wherever vsync did not hold it back. It now sleeps until a deadline that moves
on by whole frames, so what one frame sleeps too long the next one makes up.

This is https://github.com/kivy/kivy/pull/9548, commit 70c65a53 of Kivy's
master. As there, only the default clock is changed: the ones of `kivy_clock`
that can be interrupted have an idle() of their own.

It belongs together with the patch of animation.py.
'''
from py_patcher import *  # type: ignore


@merge
class ClockBaseBehavior:

    @modify
    def __init__():
        insert_after(
            'self._duration_ts0 = self._start_tick = self._last_tick = ...',
            'self._frame_deadline = self._last_tick')

    @override
    def idle(self):
        '''(internal) waits here until the next frame.
        '''
        fps = self._max_fps
        if fps > 0:
            usleep = self.usleep
            deadline = self._next_frame_deadline(fps)
            sleeptime = deadline - self.time()
            while sleeptime > 0:
                usleep(1000000 * sleeptime)
                sleeptime = deadline - self.time()

        current = self.time()
        self._dt = current - self._last_tick
        self._last_tick = current
        return current

    @override
    async def async_idle(self):
        '''(internal) async version of :meth:`idle`.
        '''
        fps = self._max_fps
        if fps > 0:
            deadline = self._next_frame_deadline(fps)
            sleeptime = deadline - self.time()
            if sleeptime <= 0:
                await self._async_lib.sleep(0)
            while sleeptime > 0:
                await self._async_lib.sleep(sleeptime)
                sleeptime = deadline - self.time()
        else:
            await self._async_lib.sleep(0)

        current = self.time()
        self._dt = current - self._last_tick
        self._last_tick = current
        return current

    @remove
    def _check_ready():
        ...

    @add
    def _next_frame_deadline(self, fps):
        # Deadlines advance by whole frames, so oversleeping in one frame
        # doesn't delay the following ones. When the loop falls further
        # behind (slow frames, a pause, or a maxfps change), start over.
        period = 1 / fps
        now = self.time()
        deadline = self._frame_deadline + period
        if not now - period / 3 <= deadline <= now + period:
            deadline = now
        self._frame_deadline = deadline
        return deadline

"""The things on Satellite Street that move by themselves: the dish, the tin satellites going round overhead, and a door that nobody is meant to find."""
import math
from panda3d.core import *
from direct.interval.IntervalGlobal import *
from direct.task import Task
from toontown.safezone import MBSchedule

DishPeriod = 240.0                 # how often the dish hears something, in seconds
DishListens = 14.0                 # and how long it listens for
DishTurn = 9.0                     # how long it takes to turn that way, and back
DishTowardAlley = 0.0
OrbitTime = 300.0
DoorNear = 24.0                    # a toon this close wakes the door
DoorRest = 14.0


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def dishHeading(now):
    """Where the dish points: slowly across the sky, but every few minutes it swings round to the alley and holds still. The same for everybody."""
    usual = 150.0 + 55.0 * math.sin(now * 2 * math.pi / 97.0)
    t = now % DishPeriod
    k = ease(t / DishTurn) * ease((DishTurn + DishListens + DishTurn - t) / DishTurn)
    heading = usual + (DishTowardAlley - usual) * k
    if k >= 1.0:
        heading += 0.7 * math.sin(t * 31.0) * max(0.0, math.sin(t * 2.3))      # it trembles while something crackles
    return heading, k


class MBSatelliteStreet:

    def __init__(self, geom):
        self.taskName = 'mb-satellite-street-%d' % id(self)
        self.dish = geom.find('**/satellite_dish')
        self.tins = geom.find('**/tin_satellites')
        self.halves = [(side, geom.find('**/cog_gate_' + name)) for side, name in ((-1, 'left'), (1, 'right'))]
        self.origin = geom.find('**/cog_gate_origin')
        self.glow = geom.find('**/cog_gate_glow')
        self.homes = [half.getPos() if not half.isEmpty() else None for _, half in self.halves]
        self.track = None
        self.rested = 0.0
        self.listening = False
        self.openSfx = loader.loadSfx('phase_5/audio/sfx/elevator_door_open.ogg')
        self.closeSfx = loader.loadSfx('phase_5/audio/sfx/CHQ_SOS_cage_door.ogg')
        self.crackleSfx = loader.loadSfx('phase_4/audio/sfx/MG_neg_buzzer.ogg')

    def start(self):
        taskMgr.add(self._update, self.taskName)

    def destroy(self):
        taskMgr.remove(self.taskName)
        if self.track:
            self.track.finish()
            self.track = None
        self._setGap(0.0)

    def _update(self, task):
        now = MBSchedule.now()
        if not self.dish.isEmpty():
            heading, k = dishHeading(now)
            self.dish.setH(heading)
            if k >= 1.0 and not self.listening and self.crackleSfx:
                base.playSfx(self.crackleSfx, volume=0.12, node=self.dish)
            self.listening = k >= 1.0
        if not self.tins.isEmpty():
            self.tins.setH(now * 360.0 / OrbitTime % 360.0)
        if not self.track and not self.origin.isEmpty() and globalClock.getFrameTime() > self.rested:
            if base.localAvatar.getDistance(self.origin) < DoorNear:
                self._wake()
        return Task.cont

    def _setGap(self, gap):
        """How much further apart than usual the two halves are."""
        for (side, half), home in zip(self.halves, self.homes):
            if home is not None:
                half.setX(home[0] + side * gap)
        if not self.glow.isEmpty():
            bright = min(1.6, max(0.15, 1.0 + gap * 0.55))
            self.glow.setColorScale(bright, bright, bright, 1)

    def _wake(self):
        """It grinds open a little, thinks better of it, and slams."""
        def rest():
            self.track = None
            self.rested = globalClock.getFrameTime() + DoorRest
        self.track = Sequence(
            Func(base.playSfx, self.openSfx, volume=0.7, node=self.origin),
            LerpFunc(self._setGap, 2.4, 0.0, 0.8, blendType='easeInOut'),
            Wait(0.8),
            LerpFunc(self._setGap, 0.16, 0.8, -0.72, blendType='easeIn'),
            Func(base.playSfx, self.closeSfx, volume=0.8, node=self.origin),
            LerpFunc(self._setGap, 0.10, -0.72, -0.60),
            LerpFunc(self._setGap, 0.08, -0.60, -0.72),
            Wait(3.0),
            LerpFunc(self._setGap, 5.0, -0.72, 0.0, blendType='easeInOut'),
            Func(rest))
        self.track.start()

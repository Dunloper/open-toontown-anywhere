from direct.interval.IntervalGlobal import LerpHprInterval, LerpPosHprInterval, Sequence
from panda3d.core import Vec3
from . import MBAttractions, MBPilot, Playground

class MBPlayground(Playground.Playground):
    """The Moonbeam Base playground. The Gag Shop saucer turns with its pilot looking about, the Toon HQ telescope sweeps the sky,
    the flag waves, the floating weight strains at its rope and the pilot snores, the duck and the lily pads
    bob on the pond; everything that has to match for all players is in MBAttractions."""

    DuckZ = -0.9                # the pond's surface
    DuckH = -110                # facing the docks

    def __init__(self, loader, parentFSM, doneEvent):
        Playground.Playground.__init__(self, loader, parentFSM, doneEvent)
        self.movingParts = []
        self.attractions = None
        self.pilot = None
        self.lilies = []

    def load(self):
        Playground.Playground.load(self)
        # where each lily pad rests: they rock about this, each at its own pace
        self.lilies = [(np, np.getPos(), np.getHpr()) for np in self.loader.geom.findAllMatches('**/mb_lily_*')]
        seat = self.loader.geom.find('**/mb_pilot')
        # only the newer rocket has a cockpit with a chair in it
        if not seat.isEmpty() and not self.loader.geom.find('**/cl_rocket').isEmpty():
            self.pilot = MBPilot.MBPilot(seat)

    def enter(self, requestStatus):
        self.startMovingParts()
        Playground.Playground.enter(self, requestStatus)

    def exit(self):
        self.stopMovingParts()
        Playground.Playground.exit(self)

    def unload(self):
        self.stopMovingParts()
        self.lilies = []
        if self.pilot:
            self.pilot.destroy()
            self.pilot = None
        Playground.Playground.unload(self)

    def exitStopped(self):
        # whatever ends the stop (a teleport, a trolley, the button), the telescope's view must not stay on the screen
        if self.attractions:
            self.attractions.closeScope(walk=False)
        Playground.Playground.exitStopped(self)

    def startMovingParts(self):
        self.stopMovingParts()
        geom = self.loader.geom
        self.attractions = MBAttractions.MBAttractions(self, geom)
        self.attractions.start()
        for name, seconds, a, b in (('mb_alien', 4.0, 35, -35), ('mb_telescope', 9.0, 28, -24), ('mb_flag', 2.0, -9, 9)):
            np = geom.find('**/' + name)
            if np.isEmpty():
                self.notify.warning('moving part not found: %s' % name)
                continue
            a, b = Vec3(a, 0, 0), Vec3(b, 0, 0)
            self.movingParts.append(Sequence(LerpHprInterval(np, seconds, b, a, blendType='easeInOut'), LerpHprInterval(np, seconds, a, b, blendType='easeInOut')))
        saucer = geom.find('**/mb_saucer')
        if not saucer.isEmpty():
            self.movingParts.append(LerpHprInterval(saucer, 36.0, Vec3(360, 0, 0), Vec3(0, 0, 0)))
        weight = geom.find('**/mb_weight')
        if not weight.isEmpty():
            a, b = Vec3(0, -1.5, -3), Vec3(0, 2, 3.5)
            self.movingParts.append(Sequence(LerpHprInterval(weight, 3.2, b, a, blendType='easeInOut'), LerpHprInterval(weight, 3.2, a, b, blendType='easeInOut')))
        duck = geom.find('**/mb_duck')
        if not duck.isEmpty():
            pos = duck.getPos()
            pos.setZ(self.DuckZ)
            low, high = pos - Vec3(0, 0, 0.09), pos + Vec3(0, 0, 0.09)
            a, b = Vec3(self.DuckH - 14, 2, -3), Vec3(self.DuckH + 14, -2, 3)
            self.movingParts.append(Sequence(LerpPosHprInterval(duck, 2.4, high, b, low, a, blendType='easeInOut'), LerpPosHprInterval(duck, 2.4, low, a, high, b, blendType='easeInOut')))
        for i, (pad, pos, hpr) in enumerate(self.lilies):
            seconds = 1.9 + 0.23 * i
            low, high = pos - Vec3(0, 0, 0.02), pos + Vec3(0, 0, 0.035)
            a, b = hpr + Vec3(-2.5, 1.2, -0.9), hpr + Vec3(2.5, -1.2, 0.9)
            self.movingParts.append(Sequence(LerpPosHprInterval(pad, seconds, high, b, low, a, blendType='easeInOut'), LerpPosHprInterval(pad, seconds, low, a, high, b, blendType='easeInOut')))
        for interval in self.movingParts:
            interval.loop()
        if self.pilot:
            self.pilot.start()

    def stopMovingParts(self):
        if self.attractions:
            self.attractions.destroy()
            self.attractions = None
        for interval in self.movingParts:
            interval.finish()
        self.movingParts = []
        if self.pilot:
            self.pilot.stop()

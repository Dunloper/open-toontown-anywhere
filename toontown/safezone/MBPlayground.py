from direct.interval.IntervalGlobal import LerpHprInterval, Sequence
from panda3d.core import Vec3
from . import MBAttractions, Playground

class MBPlayground(Playground.Playground):
    """The Moonbeam Base playground. The Gag Shop saucer turns with its pilot looking about, the Toon HQ telescope sweeps the sky and
    the flag waves; everything that has to match for all players is in MBAttractions."""

    def __init__(self, loader, parentFSM, doneEvent):
        Playground.Playground.__init__(self, loader, parentFSM, doneEvent)
        self.movingParts = []
        self.attractions = None

    def enter(self, requestStatus):
        self.startMovingParts()
        Playground.Playground.enter(self, requestStatus)

    def exit(self):
        self.stopMovingParts()
        Playground.Playground.exit(self)

    def unload(self):
        self.stopMovingParts()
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
        for interval in self.movingParts:
            interval.loop()

    def stopMovingParts(self):
        if self.attractions:
            self.attractions.destroy()
            self.attractions = None
        for interval in self.movingParts:
            interval.finish()
        self.movingParts = []

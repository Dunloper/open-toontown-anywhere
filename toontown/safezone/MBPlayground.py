from direct.interval.IntervalGlobal import LerpHprInterval, LerpPosInterval, LerpScaleInterval, Sequence
from panda3d.core import Point3, Vec3
from . import Playground

class MBPlayground(Playground.Playground):
    """The Moonbeam Base playground, with its few slow moving parts: the rocket hovers on its steam, the Gag Shop saucer
    turns with its pilot looking about, and the Toon HQ telescope sweeps the sky."""

    def __init__(self, loader, parentFSM, doneEvent):
        Playground.Playground.__init__(self, loader, parentFSM, doneEvent)
        self.movingParts = []

    def enter(self, requestStatus):
        self.startMovingParts()
        Playground.Playground.enter(self, requestStatus)

    def exit(self):
        self.stopMovingParts()
        Playground.Playground.exit(self)

    def unload(self):
        self.stopMovingParts()
        Playground.Playground.unload(self)

    def startMovingParts(self):
        self.stopMovingParts()
        geom = self.loader.geom

        def there_and_back(interval, node, seconds, a, b):
            return Sequence(interval(node, seconds, b, a, blendType='easeInOut'),
                            interval(node, seconds, a, b, blendType='easeInOut'))

        for name, build in (
                ('mb_rocket', lambda np, pos: there_and_back(LerpPosInterval, np, 3.0, pos, pos + Vec3(0, 0, 1.1))),
                ('mb_puffs_0', lambda np, pos: there_and_back(LerpScaleInterval, np, 3.0, Vec3(1), Vec3(1.07, 1.07, 1.2))),
                ('mb_puffs_1', lambda np, pos: there_and_back(LerpScaleInterval, np, 3.0, Vec3(1.07, 1.07, 1.2), Vec3(1))),
                ('mb_saucer', lambda np, pos: LerpHprInterval(np, 36.0, Vec3(360, 0, 0), Vec3(0, 0, 0))),
                ('mb_alien', lambda np, pos: there_and_back(LerpHprInterval, np, 4.0, Vec3(-35, 0, 0), Vec3(35, 0, 0))),
                ('mb_telescope', lambda np, pos: there_and_back(LerpHprInterval, np, 9.0, Vec3(-24, 0, 0), Vec3(28, 0, 0)))):
            np = geom.find('**/' + name)
            if np.isEmpty():
                self.notify.warning('moving part not found: %s' % name)
                continue
            interval = build(np, Point3(np.getPos()))
            interval.loop()
            self.movingParts.append(interval)

    def stopMovingParts(self):
        for interval in self.movingParts:
            interval.finish()
        self.movingParts = []

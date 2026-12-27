from direct.interval.IntervalGlobal import Func, LerpColorScaleInterval, LerpHprInterval, LerpPosInterval, LerpScaleInterval, Parallel, Sequence, Wait
from panda3d.core import LODNode, Point3, TextNode, Vec3, Vec4
from toontown.toon import Toon, ToonDNA
from toontown.toonbase import ToontownGlobals

class MBPilot:
    """The rocket's pilot at Moonbeam Base: a cat, fast asleep in the cockpit chair. It is a toon like any other, posed rather than
    animated, and it is only drawn when somebody is close enough to look in through the window."""
    SeenFrom = 46
    ZColor = Vec4(0.87, 0.97, 1.0, 1.0)

    def __init__(self, seat):
        lod = LODNode('mb_pilot_lod')
        self.root = seat.attachNewNode(lod)
        near = self.root.attachNewNode('near')
        lod.addSwitch(self.SeenFrom, 0)

        dna = ToonDNA.ToonDNA()
        dna.newToonFromProperties('css', 'ss', 's', 'm', 9, 0, 9, 9, 7, 0, 7, 0, 7, 0)
        self.toon = Toon.Toon()
        self.toon.setDNA(dna)
        self.toon.useLOD(1000)
        self.toon.pose('sit', 10)
        self.toon.closeEyes()
        self.toon.reparentTo(near)
        self.toon.setPosHprScale(0, -3.86, -0.95, 180, 0, 0, 1.22, 1.22, 1.22)
        for shadow in self.toon.findAllMatches('**/*hadow*'):
            shadow.hide()
        self.head = self.toon.find('**/__Actor_head')

        self.letters = []
        for i in range(3):
            text = TextNode('mb_z')
            text.setFont(ToontownGlobals.getSignFont())
            text.setText('Z')
            text.setAlign(TextNode.ACenter)
            text.setTextColor(self.ZColor)
            letter = near.attachNewNode(text)
            letter.setBillboardPointEye()
            letter.setTransparency(1)
            letter.hide()
            self.letters.append(letter)
        self.intervals = []

    def start(self):
        self.stop()
        # breathing: the head sinks and lifts, the chest fills
        if not self.head.isEmpty():
            low, high = Vec3(0, -24, 14), Vec3(0, -15, 14)
            self.intervals.append(Sequence(LerpHprInterval(self.head, 2.1, high, low, blendType='easeInOut'), LerpHprInterval(self.head, 1.7, low, high, blendType='easeInOut')))
        out, full = Vec3(1.22, 1.22, 1.22), Vec3(1.25, 1.27, 1.23)
        self.intervals.append(Sequence(LerpScaleInterval(self.toon, 2.1, full, out, blendType='easeInOut'), LerpScaleInterval(self.toon, 1.7, out, full, blendType='easeInOut')))
        # one Z after another drifts up from the pilot's nose
        for i, letter in enumerate(self.letters):
            a, b = Point3(0.6, -3.7, 1.75), Point3(1.45, -4.0, 2.85)
            clear = Vec4(1, 1, 1, 0)
            drift = Parallel(
                LerpPosInterval(letter, 3.3, b, a),
                LerpScaleInterval(letter, 3.3, 0.7, 0.25),
                Sequence(LerpColorScaleInterval(letter, 0.5, Vec4(1, 1, 1, 1), clear), Wait(1.8), LerpColorScaleInterval(letter, 1.0, clear, Vec4(1, 1, 1, 1))))
            self.intervals.append(Sequence(Wait(0.1 + 1.26 * i), Func(letter.show), drift, Func(letter.hide), Wait(0.4 + 1.26 * (2 - i))))
        for interval in self.intervals:
            interval.loop()

    def stop(self):
        for interval in self.intervals:
            interval.finish()
        self.intervals = []

    def destroy(self):
        self.stop()
        self.toon.delete()
        self.root.removeNode()

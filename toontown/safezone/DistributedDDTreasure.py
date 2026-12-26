from direct.interval.IntervalGlobal import LerpHprInterval
from panda3d.core import Vec3
from toontown.hood import ZoneUtil
from toontown.toonbase import ToontownGlobals
from . import DistributedSZTreasure

class DistributedDDTreasure(DistributedSZTreasure.DistributedSZTreasure):
    """Dock Harbor's starfish. Moonbeam Base uses the same object, shown as a turning gold star."""

    def __init__(self, cr):
        DistributedSZTreasure.DistributedSZTreasure.__init__(self, cr)
        self.modelPath = 'phase_6/models/props/starfish_treasure'
        self.grabSoundPath = 'phase_4/audio/sfx/SZ_DD_treasure.ogg'
        self.spinIval = None

    def announceGenerate(self):
        if ZoneUtil.getCanonicalZoneId(self.zoneId) == ToontownGlobals.MoonbeamBase:
            self.modelPath = 'phase_8/models/props/MB_star'
        DistributedSZTreasure.DistributedSZTreasure.announceGenerate(self)
        if self.modelPath == 'phase_8/models/props/MB_star' or getattr(self, 'defaultModelPath', None) == 'phase_8/models/props/MB_star':
            self.spinIval = LerpHprInterval(self.treasure, 5.0, Vec3(360, 0, 0), Vec3(0, 0, 0))
            self.spinIval.loop()

    def disable(self):
        if self.spinIval:
            self.spinIval.pause()
            self.spinIval = None
        DistributedSZTreasure.DistributedSZTreasure.disable(self)

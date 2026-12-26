from direct.directnotify import DirectNotifyGlobal
from . import HoodDataAI
from toontown.toonbase import ToontownGlobals
from toontown.safezone import DistributedTrolleyAI
from toontown.safezone import MBTreasurePlannerAI

class MBHoodDataAI(HoodDataAI.HoodDataAI):
    notify = DirectNotifyGlobal.directNotify.newCategory('MBHoodDataAI')

    def __init__(self, air, zoneId=None):
        hoodId = ToontownGlobals.MoonbeamBase
        if zoneId == None:
            zoneId = hoodId
        HoodDataAI.HoodDataAI.__init__(self, air, zoneId, hoodId)

    def startup(self):
        HoodDataAI.HoodDataAI.startup(self)
        trolley = DistributedTrolleyAI.DistributedTrolleyAI(self.air)
        trolley.generateWithRequired(self.zoneId)
        trolley.start()
        self.addDistObj(trolley)
        self.treasurePlanner = MBTreasurePlannerAI.MBTreasurePlannerAI(self.zoneId)
        self.treasurePlanner.start()
        self.starPlanner = MBTreasurePlannerAI.MBStarPlannerAI(self.zoneId)
        self.starPlanner.start()

    def shutdown(self):
        self.starPlanner.stop()
        self.starPlanner.deleteAllTreasuresNow()
        self.starPlanner = None
        HoodDataAI.HoodDataAI.shutdown(self)

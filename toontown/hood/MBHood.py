from . import ToonHood
from toontown.safezone import MBSafeZoneLoader
from toontown.town import MBTownLoader
from toontown.toonbase.ToontownGlobals import *

class MBHood(ToonHood.ToonHood):
    """Moonbeam Base and its streets, Comet Court and Satellite Street."""

    def __init__(self, parentFSM, doneEvent, dnaStore, hoodId):
        ToonHood.ToonHood.__init__(self, parentFSM, doneEvent, dnaStore, hoodId)
        self.id = MoonbeamBase
        self.townLoaderClass = MBTownLoader.MBTownLoader
        self.safeZoneLoaderClass = MBSafeZoneLoader.MBSafeZoneLoader
        self.storageDNAFile = None
        self.skyFile = 'phase_8/models/props/MB_sky'
        self.spookySkyFile = 'phase_8/models/props/MB_sky'
        self.titleColor = (0.78, 0.7, 1.0, 1.0)

    def load(self):
        ToonHood.ToonHood.load(self)
        self.parentFSM.getStateNamed('MBHood').addChild(self.fsm)

    def unload(self):
        self.parentFSM.getStateNamed('MBHood').removeChild(self.fsm)
        ToonHood.ToonHood.unload(self)

    def enter(self, *args):
        ToonHood.ToonHood.enter(self, *args)

    def exit(self):
        ToonHood.ToonHood.exit(self)

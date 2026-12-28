from . import MBSatelliteStreet, Street
from toontown.toonbase import ToontownGlobals


class MBStreet(Street.Street):
    """Comet Court and Satellite Street, the streets outside Moonbeam Base."""

    def __init__(self, loader, parentFSM, doneEvent):
        Street.Street.__init__(self, loader, parentFSM, doneEvent)
        self.movingParts = None

    def enter(self, requestStatus, visibilityFlag=1, arrowsOn=1):
        Street.Street.enter(self, requestStatus, visibilityFlag, arrowsOn)
        if self.loader.canonicalBranchZone == ToontownGlobals.SatelliteStreet:
            self.movingParts = MBSatelliteStreet.MBSatelliteStreet(self.loader.geom)
            self.movingParts.start()

    def exit(self, visibilityFlag=1):
        if self.movingParts:
            self.movingParts.destroy()
            self.movingParts = None
        Street.Street.exit(self, visibilityFlag)

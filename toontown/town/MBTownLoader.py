from . import MBStreet, TownLoader
from toontown.suit import Suit
from toontown.toonbase import ToontownGlobals


class MBTownLoader(TownLoader.TownLoader):

    def __init__(self, hood, parentFSM, doneEvent):
        TownLoader.TownLoader.__init__(self, hood, parentFSM, doneEvent)
        self.streetClass = MBStreet.MBStreet
        self.musicFile = 'phase_4/audio/bgm/FF_safezone.ogg'
        self.activityMusicFile = 'phase_8/audio/bgm/DL_SZ_activity.ogg'
        self.townStorageDNAFile = 'phase_8/dna/storage_MB_town.dna'
        self.usualSky = None

    def load(self, zoneId):
        TownLoader.TownLoader.load(self, zoneId)
        Suit.loadSuits(3)
        if self.canonicalBranchZone == ToontownGlobals.SatelliteStreet:
            self.townStorageDNAFile = 'phase_8/dna/storage_SAT_town.dna'
            self.__changeSky('phase_8/models/props/MB_sky_satellite')
        dnaFile = 'phase_8/dna/moonbeam_base_' + str(self.canonicalBranchZone) + '.dna'
        self.createHood(dnaFile)

    def unload(self):
        self.__restoreSky()
        Suit.unloadSuits(3)
        TownLoader.TownLoader.unload(self)

    def __changeSky(self, skyFile):
        """Satellite Street has a sky of its own: dawn over the tunnel, night over the far side."""
        if self.hood.sky.getTag('sky') != 'Regular':
            return                                      # a holiday has dressed the sky up: leave it be
        sky = loader.loadModel(skyFile, okMissing=True)
        if sky is None or sky.isEmpty():
            return
        sky.setTag('sky', 'Regular')
        sky.setFogOff()
        self.usualSky = self.hood.sky
        self.usualSky.reparentTo(hidden)
        self.hood.sky = sky

    def __restoreSky(self):
        if self.usualSky:
            self.hood.sky.removeNode()
            self.hood.sky = self.usualSky
            self.usualSky = None

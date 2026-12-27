from . import SafeZoneLoader
from . import MBPlayground

class MBSafeZoneLoader(SafeZoneLoader.SafeZoneLoader):

    def __init__(self, hood, parentFSM, doneEvent):
        SafeZoneLoader.SafeZoneLoader.__init__(self, hood, parentFSM, doneEvent)
        self.playgroundClass = MBPlayground.MBPlayground
        self.musicFile = 'phase_4/audio/bgm/FF_safezone.ogg'
        self.activityMusicFile = 'phase_8/audio/bgm/DL_SZ_activity.ogg'
        self.dnaFile = 'phase_8/dna/moonbeam_base_sz.dna'
        self.safeZoneStorageDNAFile = 'phase_8/dna/storage_MB_sz.dna'

    def createSafeZone(self, dnaFile):
        SafeZoneLoader.SafeZoneLoader.createSafeZone(self, dnaFile)
        # Moonbeam Base has fishing docks of its own. The usual ones stay underneath for their floors and posts, but are not drawn.
        if not self.geom.find('**/cl_dock*').isEmpty():
            for spot in self.geom.findAllMatches('**/fishing_spot*'):
                for part in spot.findAllMatches('**/+GeomNode'):
                    part.removeNode()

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

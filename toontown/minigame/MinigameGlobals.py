from direct.showbase import PythonUtil
from toontown.toonbase import ToontownGlobals
from toontown.hood import ZoneUtil
latencyTolerance = 10.0
MaxLoadTime = 40.0
rulesDuration = 16
JellybeanTrolleyHolidayScoreMultiplier = 2
DifficultyOverrideMult = int(1 << 16)

def QuantizeDifficultyOverride(diffOverride):
    return int(round(diffOverride * DifficultyOverrideMult)) / float(DifficultyOverrideMult)


NoDifficultyOverride = 2147483647
NoTrolleyZoneOverride = -1
SafeZones = [ToontownGlobals.ToontownCentral,
 ToontownGlobals.DockHarbor,
 ToontownGlobals.GardenGrove,
 ToontownGlobals.MelodyMeadow,
 ToontownGlobals.TheBrrrgh,
 ToontownGlobals.SlumberSprings]

def getDifficulty(trolleyZone):
    hoodZone = getSafezoneId(trolleyZone)
    return float(SafeZones.index(hoodZone)) / (len(SafeZones) - 1)


def getSafezoneId(trolleyZone):
    hoodId = ZoneUtil.getCanonicalHoodId(trolleyZone)
    if hoodId == ToontownGlobals.MoonbeamBase:
        # The trolley games have no settings of their own for Moonbeam Base: it plays like the playground before it.
        hoodId = ToontownGlobals.SlumberSprings
    return hoodId


def getScoreMult(trolleyZone):
    szId = getSafezoneId(trolleyZone)
    multiplier = PythonUtil.lerp(1.0, 1.5, float(SafeZones.index(szId)) / (len(SafeZones) - 1))
    return multiplier

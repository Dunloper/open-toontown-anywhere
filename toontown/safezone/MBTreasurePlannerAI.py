from . import RegenTreasurePlannerAI, DistributedDDTreasureAI

class MBTreasurePlannerAI(RegenTreasurePlannerAI.RegenTreasurePlannerAI):
    """Stars to pick up around Moonbeam Base. They are Dock Harbor's starfish, so no new kind of object is needed."""

    def __init__(self, zoneId):
        self.healAmount = 12
        RegenTreasurePlannerAI.RegenTreasurePlannerAI.__init__(self, zoneId, DistributedDDTreasureAI.DistributedDDTreasureAI, 'MBTreasurePlanner', 20, 2)

    def initSpawnPoints(self):
        self.spawnPoints = [(-18, 35, 0.0),
                            (-20, -28, 0.0),
                            (57, 22, 0.0),
                            (32, 15, 0.0),
                            (-48, -25, 0.0),
                            (-32, -10, 0.0),
                            (-24, -51, 0.0),
                            (-46, 14, 0.0),
                            (20, -71, 0.0),
                            (2, 66, 0.0),
                            (-83, -13, 0.0),
                            (37, -5, 0.0),
                            (35, 49, 0.0),
                            (47, -75, 0.0),
                            (-70, 12, 0.0),
                            (21, -43, 0.0)]
        return self.spawnPoints

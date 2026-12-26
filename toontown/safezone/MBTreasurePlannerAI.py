from direct.task.Task import Task
from . import MBSchedule, RegenTreasurePlannerAI, DistributedDDTreasureAI

class MBTreasurePlannerAI(RegenTreasurePlannerAI.RegenTreasurePlannerAI):
    """Stars to pick up around Moonbeam Base. They are Dock Harbor's treasures with a star's model on them
    (see DistributedDDTreasure), so no new kind of object is needed."""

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
                            (24, 40, 0.0),
                            (-83, -13, 0.0),
                            (37, -5, 0.0),
                            (35, 49, 0.0),
                            (47, -75, 0.0),
                            (-70, 12, 0.0),
                            (21, -43, 0.0)]
        return self.spawnPoints


class MBStarPlannerAI(RegenTreasurePlannerAI.RegenTreasurePlannerAI):
    """The fallen stars: when a shooting star comes down in a crater (MBSchedule says when and where) it can be picked up there,
    for more laff than an ordinary one."""

    def __init__(self, zoneId):
        self.healAmount = 25
        RegenTreasurePlannerAI.RegenTreasurePlannerAI.__init__(self, zoneId, DistributedDDTreasureAI.DistributedDDTreasureAI, 'MBStarPlanner', MBSchedule.StarPeriod, len(MBSchedule.StarSpots))

    def initSpawnPoints(self):
        self.spawnPoints = list(MBSchedule.StarSpots)
        return self.spawnPoints

    def preSpawnTreasures(self):
        pass

    def startSpawning(self):
        self.stopSpawning()
        elapsed = (MBSchedule.now() - MBSchedule.StarFall) % MBSchedule.StarPeriod
        taskMgr.doMethodLater(MBSchedule.StarPeriod - elapsed, self.upkeepTreasurePopulation, self.taskName)

    def upkeepTreasurePopulation(self, task):
        number = MBSchedule.starNumber(MBSchedule.now())
        if MBSchedule.starLands(number):
            spot = MBSchedule.starSpot(number)
            if self.treasures[spot] is None:
                self.placeTreasure(spot)
        self.startSpawning()
        return Task.done

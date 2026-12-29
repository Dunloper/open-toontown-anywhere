"""The Launchbots' own Cog buildings. Outside, a rocket stands on the shop's lot, one stage for every floor: it comes down on the shop when they take over and
goes up crooked when the toons win. Inside there are three rooms of their own. Client only: which track a building has and who is in it is the server's
business, as with every other Cog building. DistributedBuilding and DistributedSuitInterior ask here when the track is a Launchbot's."""
import math
import random
from panda3d.core import *
from direct.interval.IntervalGlobal import *
from toontown.suit import SuitDNA
MODELS = 'phase_8/models/modules/launchbot_'
Middle = Point3(15, 11, 0)                              # the foot of the rocket, on its lot
LandingHeight = 125.0
# which buildings are the Launchbots', kept after the street they stand on has gone: the rooms inside are only told the building's number
_tracks = {}
# where the Cogs stand on the top floor; a room without a balcony puts the fourth one by the way out
BossPositions = [Point3(0, 15, 0), Point3(10, 20, 0), Point3(-10, 6, 0), Point3(6, 27, 0)]
BossHs = [170, 120, 12, 160]


def isLaunchbots(track):
    return (chr(track) if isinstance(track, int) else track) == SuitDNA.launchbotDept


def remember(doId, track):
    _tracks[doId] = track


# ---------------------------------------------------------------- outside
def loadRocket(numFloors):
    rocket = loader.loadModel(MODELS + 'rocket_%d' % max(1, min(5, numFloors)))
    rocket.find('**/flame').hide()
    return rocket


def _blend(t, start, end):
    t = max(0.0, min(1.0, (t - start) / (end - start)))
    return t * t * (3 - 2 * t)


class _Rocket:
    """Moves the parts of one rocket. The building itself stays where it is, so nothing has to be put back."""

    def __init__(self, building):
        self.ship = building.find('**/ship')
        self.smoke = building.find('**/smoke')
        self.flame = building.find('**/flame')
        self.base = self.ship.getMat()

    def pose(self, x, y, z, heading, lean, roll):
        if self.ship.isEmpty():
            return
        turn = Mat4()
        composeMatrix(turn, Vec3(1), Vec3(0), Vec3(heading, lean, roll), Middle + Point3(x, y, z), CSDefault)
        self.ship.setMat(self.base * Mat4.translateMat(-Middle) * turn)

    def burn(self, size, t):
        if self.flame.isEmpty():
            return
        if size < 0.02:
            self.flame.hide()
            return
        self.flame.show()
        self.flame.setScale(1, 1, size * (1 + 0.16 * math.sin(t * 47) + 0.09 * math.sin(t * 83)))

    def puff(self, size):
        if self.smoke.isEmpty():
            return
        size = max(size, 0.01)
        self.smoke.setScale(size)
        self.smoke.setPos(Middle * (1 - size))

    def rest(self):
        self.pose(0, 0, 0, 0, 0, 0)
        self.burn(0, 0)
        self.puff(1)


def makeLanding(building, shops, duration, name):
    """The rocket comes down on its flames and presses the shop flat. building: the stashed rocket; shops: the toon buildings on the lot."""
    rocket = _Rocket(building)
    down = duration * 0.85
    heights = []
    for shop in shops:
        bounds = shop.getTightBounds()
        heights.append(max(12.0, bounds[1][2] - shop.getZ()) if bounds else 25.0)

    def fly(t):
        if building.isEmpty():
            return
        u = min(1.0, t / down)
        z = LandingHeight * (1 - u) ** 1.7
        sway = min(1.0, z / 30.0)
        rocket.pose(math.sin(t * 1.3) * 1.6 * sway, 0, z, 0, math.sin(t * 2.3) * 2.0 * sway, math.sin(t * 1.7 + 1) * 3.0 * sway)
        rocket.burn(1.0 if t < down else 1 - _blend(t, down, down + 0.5), t)
        near = _blend(u, 0.5, 1.0)
        rocket.puff(near * 1.45 if t < down else 1.45 - 0.45 * _blend(t, down, duration))
        for shop, height in zip(shops, heights):
            if not shop.isEmpty():
                dark = 1 - 0.7 * _blend(u, 0.1, 0.7)
                shop.setColorScale(dark, dark, dark, 1)
                shop.setSz(max(0.01, min(1.0, z / height)))

    def begin():
        building.unstash()
        fly(0.0)

    def finish():
        rocket.rest()
        for shop in shops:
            if not shop.isEmpty():
                shop.stash()
                shop.setScale(1)
                shop.clearColorScale()

    return Sequence(Func(begin), LerpFunctionInterval(fly, fromData=0.0, toData=duration, duration=duration), Func(finish), name=name)


def makeBlastOff(building, duration, name):
    """It coughs, hops, thinks better of it, and then goes up sideways. Takes the first half of the time; the shop has the rest."""
    rocket = _Rocket(building)
    # when, how high, how far off to the side, how far over, how much it has spun
    path = ((0.0, 0, 0, 0, 0), (0.24, 0, 0, 0, 0), (0.33, 7, 0.5, 5, 0), (0.42, 1.2, 0.2, -4, 0), (0.50, 5, 1, 7, 8), (0.78, 40, 8, 18, 70), (1.0, 165, 34, 33, 240))

    def at(u):
        for a, b in zip(path, path[1:]):
            if u <= b[0]:
                s = (u - a[0]) / (b[0] - a[0])
                s = s if a[0] >= 0.5 else s * s * (3 - 2 * s)
                return [p + (q - p) * s for p, q in zip(a[1:], b[1:])]
        return path[-1][1:]

    def fly(t):
        if building.isEmpty():
            return
        u = t / duration
        z, side, over, spin = at(u)
        shake = _blend(u, 0.0, 0.2) * (1 - _blend(u, 0.5, 0.7))
        rocket.pose(side + math.sin(t * 41) * 0.16 * shake, 0, z, spin, math.sin(t * 29) * 0.9 * shake, over + math.sin(t * 23) * 1.1 * shake)
        cough = 1.0 if u > 0.44 else (0.75 if math.sin(t * 9) + math.sin(t * 14.3) > 0.2 else 0.0) * _blend(u, 0.04, 0.12)
        rocket.burn(cough * (1.0 if u < 0.44 else 1.25), t)
        rocket.puff((1 + 0.6 * _blend(u, 0.05, 0.45)) * (1 - _blend(u, 0.62, 0.98)))

    return Sequence(LerpFunctionInterval(fly, fromData=0.0, toData=duration, duration=duration), name=name)


# ---------------------------------------------------------------- inside
def roomsAre(interior):
    """Whether these floors are the Launchbots': by the building, or (for a toon who came back to one in the middle) by who is in it.
    None: nobody to tell by yet."""
    track = _tracks.get(interior.distBldgDoId)
    if track is not None:
        return isLaunchbots(track)
    suits = interior.suits + [suit for suit, chance in interior.reserveSuits]
    if not suits:
        return None
    return any(getattr(suit.style, 'dept', None) == SuitDNA.launchbotDept for suit in suits if getattr(suit, 'style', None))


def loadFloor(floor, numFloors):
    if floor == 0:
        return loader.loadModel(MODELS + 'lobby')
    if floor == numFloors - 1:
        return loader.loadModel(MODELS + 'mission_control')
    room = loader.loadModel(MODELS + 'crew_deck')
    # further from the ground: a smaller moon in the windows, and more that will not stay put
    moons = room.find('**/moons')
    if not moons.isEmpty():
        size = 1.0 + 0.32 * (floor - 1)
        stage = TextureStage.getDefault()
        moons.setTexScale(stage, size, size)
        moons.setTexOffset(stage, 0.5 - 0.5 * size, 0.47 - 0.47 * size)
    for i in range(1, 4):
        things = room.find('**/float%d' % i)
        if things.isEmpty():
            continue
        if i > floor:
            things.removeNode()
            continue
        drift = 4.5 + i
        ival = Sequence(LerpPosInterval(things, drift, Point3(0, 0, 0.55), startPos=Point3(0, 0, -0.55), blendType='easeInOut'),
         LerpPosInterval(things, drift, Point3(0, 0, -0.55), startPos=Point3(0, 0, 0.55), blendType='easeInOut'), name='launchbot-float-%d' % i)
        ival.loop()
        room.setPythonTag('float%d' % i, ival)
    return room


def cleanupFloor(room):
    """Stop what floats before the room is taken away."""
    if room is None or room.isEmpty():
        return
    for i in range(1, 4):
        ival = room.getPythonTag('float%d' % i)
        if ival is not None:
            ival.finish()
            room.clearPythonTag('float%d' % i)

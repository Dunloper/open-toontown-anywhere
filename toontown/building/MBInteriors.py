"""The insides of the four shops at Moonbeam Base, and of the shops on its two streets. Toon HQ and the Gag Shop have rooms of their own; Astro
Pets and Space Suits You are the game's usual rooms with new wallpaper, floors and props; the streets' shops share five layouts, each shop with
its own colours and one thing on show. Everything here is drawn on the client from things it already knows, so there is
nothing new on the network, and a room that cannot be found simply falls back to the usual one."""
import math

from direct.interval.IntervalGlobal import LerpHprInterval, Sequence
from direct.showbase.DirectObject import DirectObject
from direct.task.Task import Task
from panda3d.core import NodePath, Point3, SamplerState, TextNode, TextureStage, Vec3, Vec4

from toontown.battle import SuitBattleGlobals
from toontown.distributed import ToontownDistrictStats
from toontown.hood import ZoneUtil
from toontown.safezone import MBSchedule
from toontown.toonbase import ToontownGlobals, TTLocalizer

HQRoom = 'phase_8/models/modules/HQ_interior_MB'
GagShopRoom = 'phase_8/models/modules/gagShop_interior_MB'
PetShopProps = 'phase_8/models/modules/petshop_props_MB'
ClothesShopProps = 'phase_8/models/modules/clothesShop_props_MB'
ClothesShopZone = ToontownGlobals.MoonbeamBase + 504
Maps = 'phase_8/maps/moonbeam_'
StreetRoom = 'phase_8/models/modules/street_room_%s_MB'
StreetProps = 'phase_8/models/props/street_props_MB'
SatelliteProps = 'phase_8/models/props/street_props_SAT'
StreetShopZone = ToontownGlobals.CometCourt + 500
SatelliteShopZone = ToontownGlobals.SatelliteStreet + 500
# how far a shopkeeper steps up to the back of the counter, onto a low wooden step, and how far they can be talked to from: right across it
StreetShopkeeper = {'a': 1.3, 'b': 1.5, 'c': 0.3, 'd': 1.3, 'e': 1.3}
StreetShopkeeperStep = 0.68
StreetShopkeeperReach = 4.8
# shop: layout, then the colours of the wallpaper, the panels under it, the floor and the door (the same as outside)
# a: the counter on a stage; b: stairs up to a balcony; c: a round room with a glass roof; d: a rocket's cabin; e: a pool of stars with a bridge over it
StreetShops = {
    1: ('a', (0.68, 0.93, 0.74), (1.0, 0.72, 0.45), (1.0, 0.95, 0.85), (0.36, 0.85, 0.55)),
    2: ('d', (1.0, 0.78, 0.62), (0.95, 0.45, 0.42), (1.0, 0.92, 0.80), (1.00, 0.42, 0.38)),
    3: ('c', (0.80, 0.72, 1.0), (0.45, 0.78, 0.90), (0.92, 0.90, 1.0), (0.72, 0.55, 1.00)),
    4: ('b', (0.70, 0.84, 1.0), (1.0, 0.80, 0.50), (0.94, 0.96, 1.0), (0.45, 0.68, 1.00)),
    5: ('e', (0.78, 0.68, 1.0), (1.0, 0.76, 0.38), (0.94, 0.90, 1.0), (0.71, 0.55, 1.00)),
    6: ('a', (0.66, 0.92, 1.0), (1.0, 0.66, 0.82), (0.88, 0.96, 1.0), (0.37, 0.78, 0.94)),
    7: ('d', (1.0, 0.80, 0.58), (0.46, 0.68, 0.98), (1.0, 0.94, 0.86), (1.00, 0.60, 0.35)),
    8: ('b', (1.0, 0.74, 0.86), (0.58, 0.90, 0.78), (1.0, 0.92, 0.96), (1.00, 0.56, 0.75)),
    9: ('c', (0.70, 0.76, 1.0), (1.0, 0.72, 0.84), (0.92, 0.93, 1.0), (0.48, 0.55, 1.00)),
    10: ('e', (0.66, 0.92, 0.82), (0.90, 0.52, 0.46), (0.92, 1.0, 0.95), (0.37, 0.85, 0.66)),
    11: ('a', (1.0, 0.88, 0.56), (0.94, 0.48, 0.44), (1.0, 0.95, 0.86), (1.00, 0.42, 0.38)),
    12: ('c', (0.86, 0.72, 1.0), (0.98, 0.70, 0.36), (0.97, 0.91, 1.0), (0.69, 0.49, 1.00)),
    13: ('d', (0.98, 0.82, 0.70), (0.74, 0.50, 0.38), (1.0, 0.92, 0.84), (0.82, 0.50, 0.35)),
    14: ('b', (1.0, 0.72, 0.84), (0.52, 0.76, 1.0), (1.0, 0.93, 0.95), (1.00, 0.53, 0.75)),
    15: ('e', (0.70, 0.86, 1.0), (0.60, 0.50, 0.94), (0.92, 0.95, 1.0), (0.42, 0.63, 1.00)),
    16: ('a', (1.0, 0.92, 0.60), (0.64, 0.52, 0.96), (0.97, 0.95, 1.0), (0.63, 0.49, 1.00)),
    17: ('d', (0.68, 0.94, 0.78), (1.0, 0.64, 0.60), (0.93, 1.0, 0.95), (0.37, 0.86, 0.60)),
    18: ('c', (1.0, 0.74, 0.70), (0.44, 0.68, 0.96), (1.0, 0.94, 0.90), (1.00, 0.42, 0.38)),
    19: ('e', (0.74, 0.80, 1.0), (1.0, 0.78, 0.36), (0.93, 0.94, 1.0), (0.42, 0.55, 1.00)),
}

# the same for Satellite Street
SatelliteShops = {
    1: ('a', (1.0, 0.90, 0.60), (1.0, 0.60, 0.40), (1.0, 0.96, 0.86), (1.0, 0.60, 0.35)),
    2: ('b', (1.0, 0.76, 0.66), (0.98, 0.72, 0.34), (1.0, 0.93, 0.86), (1.0, 0.42, 0.38)),
    3: ('c', (0.70, 0.90, 1.0), (1.0, 0.62, 0.78), (0.92, 0.97, 1.0), (0.37, 0.72, 0.94)),
    4: ('d', (0.80, 0.72, 1.0), (0.52, 0.82, 0.72), (0.94, 0.91, 1.0), (0.63, 0.49, 1.0)),
    5: ('e', (0.62, 0.70, 1.0), (1.0, 0.80, 0.46), (0.88, 0.91, 1.0), (0.45, 0.55, 1.0)),
    6: ('a', (0.62, 0.58, 0.72), (0.46, 0.42, 0.58), (0.66, 0.62, 0.74), (0.55, 0.52, 0.68)),
    7: ('b', (0.82, 0.70, 1.0), (1.0, 0.80, 0.44), (0.95, 0.90, 1.0), (0.69, 0.49, 1.0)),
    8: ('c', (1.0, 0.74, 0.78), (0.74, 0.34, 0.52), (1.0, 0.92, 0.90), (0.92, 0.38, 0.55)),
    9: ('d', (0.68, 0.88, 1.0), (1.0, 0.52, 0.68), (0.92, 0.96, 1.0), (0.37, 0.72, 0.86)),
    10: ('e', (0.74, 0.94, 0.72), (0.92, 0.46, 0.40), (0.95, 1.0, 0.92), (0.36, 0.85, 0.55)),
    11: ('d', (0.62, 0.88, 1.0), (1.0, 0.80, 0.50), (1.0, 0.95, 0.82), (0.42, 0.68, 1.0)),
    12: ('b', (1.0, 0.80, 0.88), (0.62, 0.80, 1.0), (1.0, 0.95, 0.97), (1.0, 0.53, 0.75)),
    13: ('a', (0.70, 0.94, 0.80), (0.40, 0.46, 0.70), (0.93, 1.0, 0.95), (0.37, 0.85, 0.66)),
    14: ('c', (1.0, 0.84, 0.66), (0.48, 0.60, 0.94), (1.0, 0.94, 0.86), (1.0, 0.56, 0.32)),
    15: ('e', (1.0, 0.76, 0.90), (0.50, 0.76, 1.0), (1.0, 0.93, 0.97), (1.0, 0.50, 0.78)),
    16: ('b', (0.96, 0.80, 0.66), (0.80, 0.34, 0.30), (1.0, 0.92, 0.84), (0.72, 0.48, 0.34)),
    17: ('c', (0.72, 0.82, 1.0), (0.56, 0.42, 0.90), (0.93, 0.95, 1.0), (0.45, 0.63, 1.0)),
    18: ('d', (0.86, 0.74, 1.0), (1.0, 0.78, 0.40), (0.96, 0.92, 1.0), (0.71, 0.52, 1.0)),
    19: ('e', (0.66, 0.90, 0.92), (0.90, 0.66, 0.42), (0.92, 0.98, 0.98), (0.37, 0.78, 0.80)),
}
# the one shop with nobody looking after it
DeadAir = SatelliteShopZone + 6


def isMoonbeam():
    hood = getattr(base.cr.playGame, 'hood', None)
    return hood is not None and ZoneUtil.getCanonicalHoodId(hood.id) == ToontownGlobals.MoonbeamBase


def loadRoom(room, usualRoom):
    """Moonbeam Base's own room when we are there, or else the usual one."""
    if isMoonbeam():
        model = loader.loadModel(room, okMissing=True)
        if model is not None and not model.isEmpty():
            return model
    return loader.loadModel(usualRoom)


# ----------------------------------------------------------------------------------------------- new clothes for the usual rooms
def __paper(parts, name, scale=None, plain=False):
    texture = loader.loadTexture(Maps + name + '.jpg')
    texture.setWrapU(SamplerState.WMRepeat)
    texture.setWrapV(SamplerState.WMRepeat)
    texture.setMinfilter(SamplerState.FTLinearMipmapLinear)
    for part in parts:
        part.setTexture(texture, 200)
        part.setColorScale(1, 1, 1, 1)
        if plain:
            part.setColor(1, 1, 1, 1, 200)
        if scale:
            part.setTexScale(TextureStage.getDefault(), *scale)


def __textured(room, word):
    return [part for part in room.findAllMatches('**/+GeomNode') if any(word in t.getName() for t in part.findAllTextures())]


def dressPetShop(room):
    """Paw prints on the walls, and the fish tank looks out on the moon."""
    if not isMoonbeam():
        return
    props = loader.loadModel(PetShopProps, okMissing=True)
    if props is None or props.isEmpty():
        return
    __paper(__textured(room, 'Wallpaper'), 'pet_wall')
    __paper(__textured(room, 'flooring'), 'pet_floor', plain=True)
    for name in ('PetShopInteriorAquariumWater', 'sand', 'rug', 'PetShopInteriorSeaweed*', 'PetShopInteriorCoral*'):
        for part in room.findAllMatches('**/' + name):
            part.hide()
    top = room.find('**/AquariumTop')
    if not top.isEmpty():
        top.hide()                          # nothing but sky up there
    ceiling = room.find('**/polySurface12')
    if not ceiling.isEmpty():
        ceiling.setTextureOff(300)
        ceiling.setColor(0.36, 0.34, 0.72, 1, 300)
    window = room.find('**/polySurface11')
    if not window.isEmpty() and window.node().isGeomNode() and window.node().getNumGeoms() > 1:
        window.node().removeGeom(1)         # the murky glass
    props.reparentTo(room)


def isClothesShop(zoneId):
    return ZoneUtil.getCanonicalZoneId(zoneId) == ClothesShopZone


def dressClothesShop(room):
    """Buttons on the walls, a button for a rug, and space suits on stands."""
    props = loader.loadModel(ClothesShopProps, okMissing=True)
    if props is None or props.isEmpty():
        return
    for part in room.findAllMatches('**/random_*'):
        name = part.getName()
        if name.endswith('TI_wallpaper') or name.endswith('TI_wallpaper_border'):
            __paper([part], 'suit_wall', (0.5, 0.5))
        elif name.endswith('TI_wainscotting'):
            __paper([part], 'suit_panel', (2, 1))
        elif name.endswith('TI_floor'):
            __paper([part], 'suit_floor')
        elif name.endswith('TI_couch'):
            __paper([part], 'fabric')
        elif any(word in name for word in ('coatrack', 'umbrella', 'lamp_tall', 'bookcase', 'ending_table', 'chair', 'rug', 'couch_1person')):
            part.hide()
    for part in room.findAllMatches('**/doors_and_windows'):
        part.hide()
    ceiling = room.find('**/ceiling')
    if not ceiling.isEmpty():
        ceiling.setColorScale(0.55, 0.5, 1, 1)
    props.reparentTo(room)


# ----------------------------------------------------------------------------------------------- the shops on Comet Court and Satellite Street
def __streetShop(zoneId):
    """(shop number, its colours, the things on show) or None if it is not one of ours"""
    zoneId = ZoneUtil.getCanonicalZoneId(zoneId)
    for first, shops, props in ((StreetShopZone, StreetShops, StreetProps), (SatelliteShopZone, SatelliteShops, SatelliteProps)):
        if zoneId - first in shops:
            return zoneId - first, shops[zoneId - first], props
    return None


def streetShopDoor(zoneId):
    r, g, b = __streetShop(zoneId)[1][4]
    return Vec4(r, g, b, 1)


def loadStreetShop(zoneId):
    """The room for one of the street's shops, painted and with its prop and its sign in place, or None to use the usual room."""
    found = __streetShop(zoneId)
    if found is None:
        return None
    shop, (layout, wall, panel, floor, _), propsModel = found
    room = loader.loadModel(StreetRoom % layout, okMissing=True)
    if room is None or room.isEmpty():
        return None
    for name, color in (('tint_wall', wall), ('tint_panel', panel), ('tint_floor', floor)):
        for part in room.findAllMatches('**/' + name):
            part.setColorScale(color[0], color[1], color[2], 1)
    keeper = room.find('**/npc_origin_0')
    if not keeper.isEmpty():
        keeper.setPos(keeper, 0, StreetShopkeeper[layout], StreetShopkeeperStep)
        keeper.setTag('reach', str(StreetShopkeeperReach))
    props = loader.loadModel(propsModel, okMissing=True)
    if props is not None and not props.isEmpty():
        extra = props.find('**/extra_%d' % shop)
        if not extra.isEmpty():
            extra.reparentTo(room)
        for name, place in (('prop_%d', 'prop_origin'), ('sign_%d', 'shop_sign')):
            part = props.find('**/' + name % shop)
            spot = room.find('**/' + place)
            if not part.isEmpty() and not spot.isEmpty():
                part.reparentTo(spot)
        ware = props.find('**/ware_%d' % shop)
        if not ware.isEmpty():
            for i, spot in enumerate(room.findAllMatches('**/ware_origin_*')):
                small = ware.copyTo(spot)
                small.setH((i * 47) % 50 - 25)
                spot.flattenStrong()
    if ZoneUtil.getCanonicalZoneId(zoneId) == DeadAir:
        for part in room.getChildren():
            if not part.getName().startswith('npc_origin'):
                scale = part.getColorScale()
                part.setColorScale(*[scale[i] * MBDeadAir.Gloom[i] for i in range(4)])
    return room


def streetShopRoom(zoneId, room):
    """What looks after the room."""
    if ZoneUtil.getCanonicalZoneId(zoneId) == DeadAir:
        return MBDeadAir(room)
    return MBStreetShop(room)


# ----------------------------------------------------------------------------------------------- things that move, and things that tell the time
class MBRoom(DirectObject):
    """Looks after a room while a toon is in it."""

    def __init__(self, room):
        self.room = room
        self.taskName = 'mb-room-%d' % id(self)
        self.intervals = []

    def start(self):
        for interval in self.intervals:
            interval.loop()
        taskMgr.add(self._update, self.taskName)

    def destroy(self):
        self.ignoreAll()
        taskMgr.remove(self.taskName)
        for interval in self.intervals:
            interval.finish()
        self.intervals = []
        self.room = None

    def _update(self, task):
        return Task.cont


class MBStreetShop(MBRoom):
    """The thing on show turns slowly on its stand."""

    def __init__(self, room):
        MBRoom.__init__(self, room)
        prop = room.find('**/prop_origin')
        if not prop.isEmpty():
            self.intervals.append(LerpHprInterval(prop, 40.0, Vec3(360, 0, 0), Vec3(0, 0, 0)))


class MBDeadAir(MBRoom):
    """The lights are down, and the old radio is not quite as dead as it looks."""
    Gloom = Vec4(0.50, 0.47, 0.62, 1)
    Hum = 'phase_8/audio/sfx/moonbeam_radio.ogg'
    Volume = 0.45

    def __init__(self, room):
        MBRoom.__init__(self, room)
        self.radio = room.find('**/prop_origin')
        self.sound = None

    def start(self):
        MBRoom.start(self)
        self.sound = base.loader.loadSfx(self.Hum)
        if self.sound:
            base.playSfx(self.sound, looping=1, volume=self.Volume)

    def destroy(self):
        if self.sound:
            self.sound.stop()
            self.sound = None
        MBRoom.destroy(self)

    def _update(self, task):
        if not self.radio.isEmpty():
            t = task.time
            glow = 0.95 + 0.12 * math.sin(t * 1.7) + 0.06 * math.sin(t * 6.1)
            if t % 9.0 < 0.5:
                glow *= 0.45 + 0.4 * abs(math.sin(t * 23.0))      # it drops out for a moment
            self.radio.setColorScale(1.5 * glow, 1.32 * glow, 1.15 * glow, 1)
        return Task.cont


class MBGagShop(MBRoom):
    """The test window behind the clerks: every so often the cannon throws a pie at the volunteer, who does not seem to mind."""
    Period = 11.0
    Flight = 0.7
    Loaded = 3.5
    Splat = 4.5

    def __init__(self, room):
        MBRoom.__init__(self, room)
        self.cannon = room.find('**/mb_cannon')
        self.pie = room.find('**/mb_flypie')
        self.buddy = room.find('**/mb_buddy')
        self.splat = room.find('**/mb_splat')
        self.ok = not (self.cannon.isEmpty() or self.pie.isEmpty() or self.buddy.isEmpty() or self.splat.isEmpty())
        if self.ok:
            self.cannonPos = self.cannon.getPos()
            self.piePos = self.pie.getPos()
            self.pieRoll = self.pie.getR()      # tipped to lie in the mouth of the cannon
            self.pieEnd = self.buddy.getPos() + Vec3(-0.9, -0.9, 7.2)
            self.pie.hide()
            self.splat.hide()
        weight = room.find('**/mb_hangweight')
        if not weight.isEmpty():
            a, b = Vec3(0, 0, -5), Vec3(0, 0, 5)
            self.intervals.append(Sequence(LerpHprInterval(weight, 2.4, b, a, blendType='easeInOut'), LerpHprInterval(weight, 2.4, a, b, blendType='easeInOut')))

    def _update(self, task):
        if not self.ok:
            return Task.cont
        t = MBSchedule.now() % self.Period
        # the barrel kicks back as it fires
        kick = math.exp(-t * 5.0) if t < 1.5 else 0.0
        self.cannon.setPos(self.cannonPos + Vec3(-0.9 * kick, 0, -0.35 * kick))
        if t < self.Flight:
            u = t / self.Flight
            pos = self.piePos + (self.pieEnd - self.piePos) * u
            pos.setZ(pos.getZ() + 4.0 * u * (1.0 - u))
            self.pie.setPos(pos)
            self.pie.setR(self.pieRoll + 380 * u)
            self.pie.show()
        elif self.pieRoll and t > self.Period - self.Loaded:
            # the next one is loaded
            self.pie.setPos(self.piePos)
            self.pie.setR(self.pieRoll)
            self.pie.show()
        else:
            self.pie.hide()
        since = t - self.Flight
        if since >= 0:
            wobble = 17.0 * math.exp(-since * 0.85) * math.sin(since * 6.6)
        else:
            wobble = 0.0
        self.buddy.setR(wobble + 1.6 * math.sin(MBSchedule.now() * 1.3))
        if 0 <= since < self.Splat:
            self.splat.show()
            self.splat.setZ(-1.1 * max(0.0, since - 2.5) ** 2 / 4.0)       # it slides off
        else:
            self.splat.hide()
        return Task.cont


class MBHQ(MBRoom):
    """Mission control: the sky and our own rocket through the glass, the little moon going round the town, and the live boards."""
    Rows = 3
    PageTime = 6.0
    AskAgain = 30.0

    def __init__(self, room):
        MBRoom.__init__(self, room)
        self.lastSecond = None
        self.sky = self.rocket = None
        self.outside = NodePath('mb_outside')
        self.outside.reparentTo(room)
        sky = loader.loadModel('phase_8/models/props/MB_sky', okMissing=True)
        if sky is not None and not sky.isEmpty():
            self.sky = sky
            sky.reparentTo(self.outside)
            sky.setBin('background', 100)
            sky.setDepthWrite(0)
            sky.setDepthTest(0)
            sky.setH(-52)
        self.__loadRocket()

        self.moon = room.find('**/mb_holo_moon')
        self.town = room.find('**/mb_holo')
        self.countdown = self.__text('text_countdown', 0, 0, 1.75, (1, 0.89, 0.48, 1))
        self.rocketText = self.__text('text_launch', 1.76, 0.76, 0.42, (0.49, 0.94, 0.63, 1))
        self.liftText = self.__text('text_launch', 1.76, -1.04, 0.42, (0.61, 0.89, 1, 1))
        self.rows = []
        for i in range(self.Rows):
            z = 1.62 - i * 2.31
            self.rows.append((self.__text('text_forecast', -0.95, z + 0.38, 0.62, (1, 1, 1, 1)),
                              self.__text('text_forecast', -0.95, z - 0.55, 0.80, (1, 0.5, 0.5, 1)),
                              self.__text('text_forecast', 4.35, z - 0.25, 1.0, (1, 0.89, 0.48, 1))))

    def __text(self, place, x, z, scale, color):
        text = TextNode(place)
        text.setFont(ToontownGlobals.getSignFont())
        text.setAlign(TextNode.ACenter)
        text.setTextColor(*color)
        spot = self.room.find('**/' + place)
        if not spot.isEmpty():
            node = spot.attachNewNode(text)
            node.setPos(x, -0.06, z)
            node.setScale(scale)
            node.setLightOff(1)
            if place == 'text_countdown':
                node.setZ(-0.55)
        return text

    def __loadRocket(self):
        """The playground is only put away while we are indoors, so the rocket can be borrowed from it."""
        geom = getattr(getattr(getattr(base.cr.playGame, 'hood', None), 'loader', None), 'geom', None)
        if geom is None or geom.isEmpty():
            return
        rocket = geom.find('**/mb_rocket')
        if rocket.isEmpty():
            return
        self.rocket = rocket.copyTo(self.outside)
        for name in ('mb_pilot', 'mb_zs'):
            for part in self.rocket.findAllMatches('**/' + name):
                part.removeNode()
        self.flame = self.rocket.find('**/mb_flame')
        if not self.flame.isEmpty():
            self.flame.hide()
        self.rocket.show()
        self.rocket.setPosHprScale(-47, 56, 3, 205, 0, 0, 1.12, 1.12, 1.12)

    def start(self):
        MBRoom.start(self)
        ToontownDistrictStats.refresh('shardInfoUpdated')
        taskMgr.doMethodLater(self.AskAgain, self.__askAgain, self.taskName + '-ask')

    def destroy(self):
        taskMgr.remove(self.taskName + '-ask')
        self.outside.removeNode()
        MBRoom.destroy(self)

    def __askAgain(self, task):
        ToontownDistrictStats.refresh('shardInfoUpdated')
        return Task.again

    def _update(self, task):
        t = MBSchedule.now()
        if self.sky:
            self.sky.setPos(base.camera.getPos(self.outside))
        if not self.moon.isEmpty():
            self.moon.setH(t * 14.0 % 360)
        if self.rocket:
            phase, u, height = MBSchedule.rocketState(t)
            self.rocket.setZ(3 + height * 1.12)
            if phase == 'away':
                self.rocket.hide()
            else:
                self.rocket.show()
            if not self.flame.isEmpty():
                if phase in ('rise', 'land'):
                    self.flame.show()
                    self.flame.setSz(1.0 + 0.15 * math.sin(t * 40.0))
                else:
                    self.flame.hide()
        second = int(t)
        if second != self.lastSecond:
            self.lastSecond = second
            self.__updateLaunch(t)
            self.__updateForecast(t)
        return Task.cont

    @staticmethod
    def clock(seconds):
        seconds = max(0, int(seconds))
        return '%02d:%02d' % (seconds // 60, seconds % 60)

    def __updateLaunch(self, t):
        phase = MBSchedule.rocketState(t)[0]
        left = MBSchedule.LaunchPeriod - t % MBSchedule.LaunchPeriod
        self.countdown.setText(self.clock(math.ceil(left)))
        words = {'rise': TTLocalizer.MBBoardLiftOff, 'away': TTLocalizer.MBBoardAway, 'land': TTLocalizer.MBBoardLanding}
        self.rocketText.setText(words.get(phase) or TTLocalizer.MBBoardLaunch % self.clock(math.ceil(left)))
        rising = MBSchedule.liftHeight(t + 0.5) - MBSchedule.liftHeight(t)
        if rising > 0.05:
            self.liftText.setText(TTLocalizer.MBBoardUp)
        elif rising < -0.05:
            self.liftText.setText(TTLocalizer.MBBoardDown)
        else:
            self.liftText.setText(TTLocalizer.MBBoardWaiting)

    def forecast(self):
        """(district, Cogs or '', seconds left) for every district: ours first, then the ones with Cogs in them, then by name."""
        out = []
        now = globalClock.getRealTime()
        for district in list(base.cr.activeDistrictMap.values()):
            if not getattr(district, 'available', 1):
                continue
            cog = getattr(district, 'invasionCog', '')
            cogs = ''
            if cog and cog in SuitBattleGlobals.SuitAttributes:
                cogs = TTLocalizer.SkeletonP if getattr(district, 'invasionSkeleton', 0) else SuitBattleGlobals.SuitAttributes[cog]['pluralname']
            ends = getattr(district, 'invasionEndsAt', 0)
            left = ends - now if ends else 0
            if cogs and ends and left <= 0:
                cogs = ''
            here = district.doId == getattr(base.localAvatar, 'defaultShard', None)
            out.append((not here, not cogs, district.name, cogs, left))
        out.sort(key=lambda d: d[:3])
        return [d[2:] for d in out]

    def __updateForecast(self, t):
        districts = self.forecast()
        pages = max(1, (len(districts) + self.Rows - 1) // self.Rows)
        first = int(t / self.PageTime) % pages * self.Rows
        for i, (name, cogs, timer) in enumerate(self.rows):
            if first + i >= len(districts):
                name.setText('')
                cogs.setText('')
                timer.setText('')
                continue
            district, invaders, left = districts[first + i]
            name.setText(district)
            if invaders:
                cogs.setText(invaders)
                cogs.setTextColor(1, 0.5, 0.5, 1)
                timer.setText(self.clock(left) if left > 0 else '')
            else:
                cogs.setText(TTLocalizer.MBBoardClear)
                cogs.setTextColor(0.49, 0.94, 0.63, 1)
                timer.setText('')

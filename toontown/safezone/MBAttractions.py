import math

from direct.directnotify import DirectNotifyGlobal
from direct.gui.DirectGui import DirectButton, DirectFrame, DGG
from direct.controls.GravityWalker import GravityWalker
from direct.interval.IntervalGlobal import LerpPosInterval
from direct.showbase.DirectObject import DirectObject
from direct.task.Task import Task
from panda3d.core import (CardMaker, Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter, NodePath,
                          Point3, TextNode, TextureStage, TransparencyAttrib)

from toontown.coghq import MovingPlatform
from toontown.toonbase import ToontownGlobals, TTLocalizer
from . import MBSchedule as S


class MBAttractions(DirectObject):
    """The things that move at Moonbeam Base: the rocket's lift and launches, the rover, shooting stars, the bounce crater and the
    telescope. They all follow MBSchedule, so there are no distributed objects and every player sees the same thing."""
    notify = DirectNotifyGlobal.directNotify.newCategory('MBAttractions')
    LiftToken = 7000            # for ToontownGlobals.SPDynamic: how other players know a toon is standing on the lift

    def __init__(self, playground, geom):
        self.playground = playground
        self.geom = geom
        self.root = geom.attachNewNode('mb_attractions')
        self.scope = None
        self.lowGravity = False
        self.lastPhase = None
        self.lastCount = None
        self.lastStar = None
        self.beepOk = True

        self.rocket = geom.find('**/mb_rocket')
        self.flame = geom.find('**/mb_flame')
        self.pilot = geom.find('**/mb_pilot')
        self.puffs = [geom.find('**/mb_puffs_%d' % i) for i in (0, 1)]
        self.rocketZ = self.rocket.getZ()

        self.lift = MovingPlatform.MovingPlatform()
        model = loader.loadModel('phase_8/models/props/MB_lift')
        self.lift.setupCopyModel(self.LiftToken, model, 'lift_floor')
        model.removeNode()
        self.lift.reparentTo(self.root)
        self.lift.setPosHpr(*S.LiftPosHpr)

        self.rover = loader.loadModel('phase_8/models/props/MB_rover')
        self.rover.reparentTo(self.root)
        self.wheels = self.rover.findAllMatches('**/mb_rover_wheel')

        self.comet = loader.loadModel('phase_8/models/props/MB_comet')
        self.comet.reparentTo(self.root)
        self.comet.hide()

        text = TextNode('mb_countdown')
        text.setFont(ToontownGlobals.getSignFont())
        text.setAlign(TextNode.ACenter)
        text.setTextColor(1, 0.85, 0.2, 1)
        self.countText = text
        self.countNode = self.root.attachNewNode(text)
        self.countNode.setPos(0, 0, 57)
        self.countNode.setScale(13)
        self.countNode.setBillboardPointEye()
        self.countNode.hide()

        sfx = base.loader.loadSfx
        self.tickSfx = sfx('phase_3.5/audio/sfx/tick_counter.ogg')
        self.launchSfx = sfx('phase_4/audio/sfx/target_launch.ogg')
        self.rumbleSfx = sfx('phase_4/audio/sfx/firework_explosion_02.ogg')
        self.starSfx = sfx('phase_4/audio/sfx/threeSparkles.ogg')
        self.beepSfx = sfx('phase_5/audio/sfx/AA_sound_bikehorn.ogg')

    def start(self):
        self.accept('entermoonbeam_scope', self.__enterScope)
        self.accept('entermoonbeam_rover', self.__touchRover)
        self.__update(None)
        # after the intervals (20), before the toons are moved and collided
        taskMgr.add(self.__update, 'mb-attractions', priority=21)

    def destroy(self):
        self.ignoreAll()
        taskMgr.remove('mb-attractions')
        taskMgr.remove('mb-rover-beep')
        self.closeScope(walk=False)
        self.__setLowGravity(False)
        if self.rocket and not self.rocket.isEmpty():
            self.rocket.setZ(self.rocketZ)
            self.rocket.show()
        if self.flame and not self.flame.isEmpty():
            self.flame.hide()
        self.lift.destroy()
        self.lift.removeNode()
        self.root.removeNode()
        self.playground = None
        self.geom = None

    # ------------------------------------------------------------------------------------------------- every frame
    def __update(self, task):
        t = S.now()
        self.lift.setZ(S.liftHeight(t))
        x, y, h = S.roverPosH(t)
        self.rover.setPosHpr(x, y, 0, h, 0, 0)
        for wheel in self.wheels:
            wheel.setP(-(t * S.RoverSpeed / 0.5 * 57.3) % 360)
        self.__updateRocket(t)
        self.__updateStar(t)
        self.__updateGravity()
        return Task.cont

    def __updateRocket(self, t):
        phase, u, height = S.rocketState(t)
        hover = 0.55 - 0.55 * math.cos(t * math.pi / 3.0)
        puff = 1.0
        if phase == 'countdown':
            puff = 1.0 + 0.45 * u
            hover *= 1.0 - u
            count = int(math.ceil(S.CountdownTime * (1.0 - u)))
            if count != self.lastCount:
                self.lastCount = count
                self.countText.setText(str(count))
                self.countNode.show()
                base.playSfx(self.tickSfx, node=self.rocket, volume=0.8)
        elif self.lastCount is not None:
            self.lastCount = None
            self.countNode.hide()
        if phase == 'rise':
            hover = 0.0
            puff = 1.45 + 0.35 * math.sin(min(1.0, u * 3.0) * math.pi)
            puff = 1.0 + (puff - 1.0) * (1.0 - S.ease(u * 1.3 - 0.3))
        elif phase == 'land':
            hover = 0.0
            puff = 1.0 + 0.6 * S.ease(u * 3.0 - 1.8) * (1.0 - S.ease(u * 12.0 - 11.0))
        elif phase == 'away':
            hover = 0.0
        if phase != self.lastPhase:
            if self.lastPhase is not None and phase == 'rise':
                base.playSfx(self.launchSfx, node=self.puffs[0])
                base.playSfx(self.rumbleSfx, node=self.puffs[0], volume=0.7)
            self.lastPhase = phase
            if phase in ('rise', 'land'):
                self.flame.show()
            else:
                self.flame.hide()
            if phase == 'away':
                self.rocket.hide()
            else:
                self.rocket.show()
        if phase in ('rise', 'land'):
            power = 1.0 if phase == 'rise' else 0.75 * (1.0 - S.ease(u * 10.0 - 9.0)) + 0.05
            self.flame.setScale(0.92 + 0.08 * math.sin(t * 40.0), 0.92 + 0.08 * math.cos(t * 37.0), power * (0.9 + 0.14 * math.sin(t * 31.0)))
        self.rocket.setZ(self.rocketZ + hover + height)
        wave = 0.035 * math.sin(t * math.pi / 3.0)
        self.puffs[0].setScale(puff + wave)
        self.puffs[1].setScale(puff - wave)
        self.pilot.setR(5.0 * math.sin(t * 0.9))

    def __updateStar(self, t):
        number = S.starNumber(t)
        u = (t % S.StarPeriod) / S.StarFall
        if u >= 1.0:
            if self.lastStar is not None:
                self.lastStar = None
                self.comet.hide()
            return
        start, end = S.starPath(number)
        if number != self.lastStar:
            self.lastStar = number
            self.comet.show()
            self.comet.setPos(*start)
            self.comet.lookAt(self.root, Point3(*end))
            if S.starLands(number):
                base.playSfx(self.starSfx, node=self.comet, volume=0.7)
        self.comet.setPos(*[a + (b - a) * u for a, b in zip(start, end)])

    # ------------------------------------------------------------------------------------------------- bounce crater
    def __updateGravity(self):
        x, y, r = S.BounceCrater
        toon = base.localAvatar
        pos = toon.getPos(self.root)
        self.__setLowGravity((pos[0] - x) ** 2 + (pos[1] - y) ** 2 < r * r)

    def __setLowGravity(self, low):
        if low == self.lowGravity:
            return
        self.lowGravity = low
        controls = base.localAvatar.controlManager.get('walk')
        if isinstance(controls, GravityWalker):
            controls.setGravity(S.BounceGravity if low else S.NormalGravity)

    # ------------------------------------------------------------------------------------------------- rover
    def __touchRover(self, entry=None):
        if not self.beepOk:
            return
        self.beepOk = False
        base.playSfx(self.beepSfx, node=self.rover, volume=0.6)
        taskMgr.doMethodLater(4.0, self.__beepAgain, 'mb-rover-beep')

    def __beepAgain(self, task):
        self.beepOk = True
        return Task.done

    # ------------------------------------------------------------------------------------------------- telescope
    def __enterScope(self, entry=None):
        place = self.playground
        if self.scope or place is None or place.fsm.getCurrentState().getName() != 'walk':
            return
        place.fsm.request('stopped')
        self.openScope()

    def openScope(self):
        self.scope = DirectFrame(parent=aspect2d, relief=DGG.FLAT, frameSize=(-4, 4, -2, 2), frameColor=(0.13, 0.10, 0.32, 1), state=DGG.NORMAL, sortOrder=DGG.FOREGROUND_SORT_INDEX)
        card = CardMaker('picture')
        card.setFrame(-1.9, 1.9, -0.95, 0.95)
        picture = self.scope.attachNewNode(card.generate())
        picture.setTexture(loader.loadTexture('phase_8/maps/moonbeam_scope.jpg'))
        self.scopeSlide = LerpPosInterval(picture, 5.0, Point3(0, 0, 0), Point3(2.9, 0, 0), blendType='easeInOut')
        self.scopeSlide.start()
        self.scope.attachNewNode(self.__makeEyepiece(0.80, 6.0, (0, 0, 0, 1)))
        self.scope.attachNewNode(self.__makeEyepiece(0.80, 0.86, (1.0, 0.81, 0.29, 1)))
        gui = loader.loadModel('phase_3/models/gui/quit_button')
        self.scopeButton = DirectButton(parent=self.scope, relief=None, image=(gui.find('**/QuitBtn_UP'), gui.find('**/QuitBtn_DN'), gui.find('**/QuitBtn_RLVR')), image_scale=(0.9, 1.1, 1.1), text=TTLocalizer.lClose, text_scale=0.055, text_pos=(0, -0.018), pos=(0, 0, -0.9), command=self.closeScope)
        gui.removeNode()

    def __makeEyepiece(self, inner, outer, color):
        """A flat ring, drawn over the picture so that only a round view of it is left."""
        data = GeomVertexData('ring', GeomVertexFormat.getV3(), Geom.UHStatic)
        vertex = GeomVertexWriter(data, 'vertex')
        tris = GeomTriangles(Geom.UHStatic)
        n = 48
        for i in range(n + 1):
            a = 2.0 * math.pi * i / n
            for r in (inner, outer):
                vertex.addData3(r * math.cos(a), 0, r * math.sin(a))
        for i in range(n):
            tris.addVertices(2 * i, 2 * i + 1, 2 * i + 3)
            tris.addVertices(2 * i, 2 * i + 3, 2 * i + 2)
        geom = Geom(data)
        geom.addPrimitive(tris)
        node = GeomNode('eyepiece')
        node.addGeom(geom)
        ring = NodePath(node)
        ring.setColor(*color)
        ring.setTwoSided(True)
        return node

    def closeScope(self, walk=True):
        if not self.scope:
            return
        self.scopeSlide.finish()
        self.scopeSlide = None
        self.scopeButton.destroy()
        self.scopeButton = None
        self.scope.destroy()
        self.scope = None
        if walk and self.playground and self.playground.fsm.getCurrentState().getName() == 'stopped':
            self.playground.fsm.request('walk')

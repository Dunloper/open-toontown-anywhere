"""What the Launchbots' attacks look like. Some borrow a movie the other Cogs already have; the rest throw something of their own or send out signal rings.
MovieSuitAttacks.doSuitAttack hands over any attack that is listed in Movies below."""
from panda3d.core import *
from direct.interval.IntervalGlobal import *
from . import MovieSuitAttacks as Attacks
from . import MovieUtil
from toontown.suit import Launchbots
from toontown.suit.SuitDNA import getSuitBodyType
facePoint = getattr(Attacks, '__toonFacePoint')
groundPoint = getattr(Attacks, '__toonGroundPoint')
missPoint = getattr(Attacks, '__toonMissPoint')


def doToss(attack, propName, scale, spin = None, handHpr = (0, 0, 0), throwSound = 'SA_powertie_throw.ogg', hitSound = 'SA_powertie_impact.ogg', damageAnims = ('conked',)):
    """Hold something up, then throw it at the toon's face, nose first."""
    suit = attack['suit']
    toon = attack['target']['toon']
    hit = attack['target']['hp'] > 0
    prop = Launchbots.loadProp(propName)
    if getSuitBodyType(attack['suitName']) == 'c':
        throwDelay, damageDelay, dodgeDelay = 1.45, 2.61, 2.34
    else:
        throwDelay, damageDelay, dodgeDelay = 2.17, 3.3, 3.1
    flight = 0.4 if hit else 0.8
    posPoints = [Point3(0.1, 0.1, -0.3), VBase3(*handHpr)]
    propTrack = Sequence(Attacks.getPropAppearTrack(prop, suit.getRightHand(), posPoints, 0.5, Point3(scale, scale, scale), scaleUpTime=0.5), Wait(throwDelay))
    aim = facePoint(toon)
    propTrack.append(Attacks.getPropThrowTrack(attack, prop, [aim], [groundPoint(attack, toon, 0.1)], hitDuration=0.4, missDuration=0.8, lookAt=aim))
    track = Parallel(Attacks.getSuitTrack(attack), propTrack, Attacks.getToonTrack(attack, damageDelay, list(damageAnims), dodgeDelay, ['sidestep']), Attacks.getSoundTrack(throwSound, delay=throwDelay + 0.95, node=suit))
    if spin:
        body = prop.getChild(0)
        track.append(Sequence(Wait(throwDelay + 1.0), LerpHprInterval(body, flight, VBase3(*spin), startHpr=VBase3(0, 0, 0))))
    if hit:
        track.append(Attacks.getSoundTrack(hitSound, delay=damageDelay - 0.05, node=toon))
    return track


def doSignal(attack, color, start, damageDelay, sound, soundDelay, shrink = 0):
    """Rings that travel from the Cog to the toon, growing on the way (or closing in, for tunnel vision)."""
    suit = attack['suit']
    battle = attack['battle']
    toon = attack['target']['toon']
    hit = attack['target']['hp'] > 0
    rings = Parallel()
    fromSize, toSize = (2.6, 0.5) if shrink else (0.4, 1.7)
    for i in range(4):
        ring = Launchbots.loadProp('signal-ring')
        ring.setColorScale(color)
        ring.setLightOff()
        target = facePoint(toon) if hit else missPoint(suit, toon, 3)
        rings.append(Sequence(Wait(start + i * 0.28),
         Func(battle.movie.needRestoreRenderProp, ring),
         Func(ring.reparentTo, suit),
         Func(ring.setPosHprScale, Point3(0, 2.2, suit.getHeight() * 0.72), Vec3(0, 0, 0), Vec3(fromSize, fromSize, fromSize)),
         Func(ring.wrtReparentTo, render),
         Func(ring.lookAt, target),
         Parallel(LerpPosInterval(ring, 0.75, pos=target), LerpScaleInterval(ring, 0.75, Vec3(toSize, toSize, toSize))),
         LerpColorScaleInterval(ring, 0.2, VBase4(color[0], color[1], color[2], 0)),
         Func(battle.movie.clearRenderProp, ring),
         Func(MovieUtil.removeProp, ring)))
    toonTrack = Attacks.getToonTrack(attack, damageDelay, ['cringe'], damageDelay - 0.7, ['sidestep'])
    return Parallel(Attacks.getSuitTrack(attack), rings, toonTrack, Attacks.getSoundTrack(sound, delay=soundDelay, node=suit))


def doPaperAirplane(attack):
    return doToss(attack, 'paper-airplane', 1.5, spin=(0, 0, 360), hitSound='SA_hardball_impact_only.ogg')


def doRocketFormula(attack):
    return doToss(attack, 'flask', 1.4, spin=(0, -720, 0), hitSound='SA_watercooler_spray_only.ogg', damageAnims=('cringe',))


def doDishOut(attack):
    return doToss(attack, 'dish', 1.6, spin=(1080, 0, 0))


def doHostileLaunch(attack):
    return doToss(attack, 'toy-rocket', 1.9, spin=(0, 0, 720), throwSound='SA_hot_air.ogg', damageAnims=('slip-backward',))


def doRadioCheck(attack):
    return doSignal(attack, VBase4(1.0, 0.62, 0.15, 0.85), 1.2, 2.3, 'SA_buzz_word.ogg', 1.2)


def doBounceSignal(attack):
    return doSignal(attack, VBase4(0.35, 0.75, 1.0, 0.85), 2.6, 3.7, 'SA_buzz_word.ogg', 2.6)


def doTunnelVision(attack):
    return doSignal(attack, VBase4(0.22, 0.16, 0.42, 0.9), 0.9, 2.0, 'SA_evil_eye.ogg', 0.8, shrink=1)


# the attack: (its movie, how long the camera stays on the Cog before it cuts to the toon)
Movies = {'PaperAirplane': (doPaperAirplane, 2.4),
 'Daydream': (Attacks.doFreezeAssets, 2.5),
 'LostInSpace': (Attacks.doParadigmShift, 1.6),
 'HoldPattern': (Attacks.doHangUp, 5.1),
 'RadioStatic': (Attacks.doPoundKey, 2.8),
 'RadioCheck': (doRadioCheck, 2.0),
 'RocketFormula': (doRocketFormula, 2.4),
 'Vacuum': (Attacks.doWithdrawal, 1.2),
 'EmptyPromise': (Attacks.doEvictionNotice, 3.2),
 'TunnelVision': (doTunnelVision, 1.7),
 'BlindSpot': (Attacks.doRubOut, 2.2),
 'SolarFlare': (Attacks.doFired, 1.7),
 'BounceSignal': (doBounceSignal, 3.4),
 'DropCall': (Attacks.doHangUp, 5.1),
 'DishOut': (doDishOut, 3.0),
 'HostileLaunch': (doHostileLaunch, 2.4),
 'PriceGouge': (Attacks.doPickPocket, 2.7),
 'Skyrocket': (Attacks.doPowerTrip, 1.1),
 'Countdown': (Attacks.doCrunch, 3.4),
 'Ignition': (Attacks.doFired, 1.7),
 'BlastOff': (Attacks.doSynergy, 1.7)}

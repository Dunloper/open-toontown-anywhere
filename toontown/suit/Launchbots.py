"""Launchbots: the fifth branch of Cogs, at home in Moonbeam Base. They wear the same three bodies as every other Cog; their heads, cloth and badge are
their own (phase_8). What they are called and how they fight is in TTLocalizer, OTPLocalizer and SuitBattleGlobals, like everyone else's."""
from panda3d.core import *
from . import SuitDNA
HEADS = 'phase_8/models/char/launchbot_heads'
PROPS = 'phase_8/models/props/launchbot_props'
CLOTH = 'phase_8/maps/launchbot_%s.jpg'
# name: size of the body, how tall it is with the head on, colour of the hands, how far in front a rake lies
Builds = {'spc': (0.97, 5.6, (0.80, 0.88, 0.97), 1.0),
 'gcn': (0.82, 6.1, (0.78, 0.81, 0.94), 0.35),
 'rsc': (1.12, 6.7, (0.78, 0.92, 0.86), 1.35),
 'ahd': (0.88, 7.7, (0.89, 0.83, 0.90), 0.6),
 'sgz': (1.27, 8.8, (0.84, 0.88, 0.95), 1.4),
 'sof': (1.10, 8.6, (1.00, 0.80, 0.38), 1.2),
 'hfl': (1.70, 9.9, (1.00, 0.84, 0.77), 2.2),
 'tbb': (1.36, 11.0, (0.90, 0.92, 0.98), 1.7)}


def isLaunchbot(name):
    return name in Builds


def getRakeOffset(name):
    return Builds[name][3]


def loadCloth(part):
    tex = loader.loadTexture(CLOTH % part)
    tex.setMinfilter(Texture.FTLinearMipmapLinear)
    tex.setMagfilter(Texture.FTLinear)
    return tex


def loadProp(name):
    """A copy of one of their props: paper-airplane, flask, toy-rocket, dish, signal-ring, pocket-pens or RocketIcon."""
    model = loader.loadModel(PROPS)
    prop = model.find('**/' + name).copyTo(hidden)
    prop.detachNode()
    model.removeNode()
    return prop


def generate(suit):
    """Dress a Suit, as Suit.generateSuit does for the others."""
    name = suit.style.name
    scale, height, hands, rake = Builds[name]
    suit.scale = scale
    suit.handColor = VBase4(hands[0], hands[1], hands[2], 1)
    suit.generateBody()
    heads = loader.loadModel(HEADS)
    suit.headParts.append(suit.instance(heads.find('**/' + name), 'modelRoot', 'joint_head'))
    heads.removeNode()
    if name == 'rsc':
        pens = loadProp('pocket-pens')
        pens.reparentTo(suit.find('**/joint_attachMeter'))
        pens.setPosHprScale(-0.8, -0.1, 0.02, 20, 0, 0, 0.85, 0.85, 0.85)
    suit.setHeight(height)

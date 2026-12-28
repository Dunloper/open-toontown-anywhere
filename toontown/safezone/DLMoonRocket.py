"""The teaser for Moonbeam Base on Dreamland's pillow. Stage 1: the rocket has been delivered in pieces, behind barriers and an
Under Construction sign. Only art the game already has is used: the pieces are cut out of the Moon Base rocket as it loads."""
from panda3d.core import (CollisionBox, CollisionNode, CullFaceAttrib, Geom, GeomNode, GeomTriangles, GeomVertexReader, NodePath, Point3)
from direct.directnotify import DirectNotifyGlobal
from toontown.toonbase import ToontownGlobals

notify = DirectNotifyGlobal.directNotify.newCategory('DLMoonRocket')

PillowZ = 1.6

# piece: (x, y, heading, pitch, roll, solid) where it lies; solid pieces are too big to walk through
Pieces = {'body': (-108, 6, 20, 0, 90, True),
          'nose': (-101, -24, -50, 0, 90, True),
          'engine': (-99, -9, 0, 0, 0, False),
          'fin0': (-101, 27, 30, 0, 90, False),
          'fin1': (-113, -25, 100, 0, 90, False),
          'fin2': (-113, 29, -40, 0, 90, False)}
Cones = ((-92, -34), (-87, -30), (-87, 23), (-92, 27))
# (x, y, height of the ground there): the foot of each flight of stairs beside the pillow, and the landing above it
StairSigns = ((-43, 55, -16.6), (-43, -55, -16.6), (-101, 61, -9.1), (-101, -61, -9.1))
StairCones = ((-44, 49, -16.6), (-40, 52, -16.6), (-44, -49, -16.6), (-40, -52, -16.6))


def _pieceOf(corners):
    """Which piece a loose bit of the rocket's mesh belongs to, from where it sits on the standing rocket."""
    xs, ys, zs = [p[0] for p in corners], [p[1] for p in corners], [p[2] for p in corners]
    if min(zs) < -5:
        x, y = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
        return 'fin0' if abs(x) < 3 and y > 0 else ('fin1' if x < 0 else 'fin2')
    if max(zs) <= 0.5:
        return 'engine'
    if min(zs) >= 25:
        return 'nose'
    return 'body'


def cutRocket(rocket):
    """The rocket is one mesh made of separate bits. Returns {piece name: NodePath}, each holding its bits' triangles."""
    meshes = [n for n in rocket.findAllMatches('**/+GeomNode') if 'mb_flame' not in str(n)]
    mesh = meshes[0]
    node = mesh.node()
    parent = {}

    def root(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    triangles = []
    for i in range(node.getNumGeoms()):
        geom = node.getGeom(i).decompose()
        reader = GeomVertexReader(geom.getVertexData(), 'vertex')
        for prim in geom.getPrimitives():
            for k in range(prim.getNumPrimitives()):
                rows = [prim.getVertex(j) for j in range(prim.getPrimitiveStart(k), prim.getPrimitiveEnd(k))]
                keys = []
                for row in rows:
                    reader.setRow(row)
                    v = reader.getData3f()
                    key = (round(v[0], 2), round(v[1], 2), round(v[2], 2))
                    parent.setdefault(key, key)
                    keys.append(key)
                for key in keys[1:]:
                    parent[root(key)] = root(keys[0])
                triangles.append((i, geom.getVertexData(), rows[:3], keys))

    bits = {}
    for triangle in triangles:
        bits.setdefault(root(triangle[3][0]), []).append(triangle)
    sorted_ = {}
    for bit in bits.values():
        name = _pieceOf([key for triangle in bit for key in triangle[3]])
        sorted_.setdefault(name, []).extend(bit)

    state = mesh.getState(rocket).compose(rocket.getNetState())
    made = {}
    for name, piece in sorted_.items():
        byGeom = {}
        for i, data, rows, keys in piece:
            byGeom.setdefault(i, (data, []))[1].append(rows)
        out = GeomNode('dl_moon_' + name)
        for i, (data, faces) in byGeom.items():
            prim = GeomTriangles(Geom.UHStatic)
            for rows in faces:
                prim.addVertices(*rows)
            geom = Geom(data)
            geom.addPrimitive(prim)
            out.addGeom(geom, node.getGeomState(i))
        made[name] = NodePath(out)
        made[name].setState(state)
    return made


def _addInside(piece):
    """The pieces are hollow shells whose faces only show from outside: a darker copy facing the other way gives them an inside."""
    inside = piece.copyTo(piece)
    inside.clearTransform()
    inside.setState(inside.getState().setAttrib(CullFaceAttrib.makeReverse(), 1))
    inside.setColorScale(0.45, 0.45, 0.58, 1, 1)


def _stand(parent, path, x, y, heading, scale, z=PillowZ):
    """A prop from the game's art with the middle of its footprint at (x, y), standing at height z (the pillow's top)."""
    holder = parent.attachNewNode('dl_moon_prop')
    model = loader.loadModel(path)
    model.reparentTo(holder)
    low, high = model.getTightBounds()
    model.setPos(-(low[0] + high[0]) / 2.0, -(low[1] + high[1]) / 2.0, -low[2])
    holder.setScale(scale)
    holder.setPosHpr(x, y, z, heading, 0, 0)
    return holder


def build(geom):
    """Puts the scene into the playground's geometry and returns its root (removeNode to take it away)."""
    scene = geom.attachNewNode('dl_moon_rocket')

    base_ = loader.loadModel('phase_8/models/neighborhoods/moonbeam_base')
    rocket = base_.find('**/mb_rocket')
    if rocket.isEmpty():
        notify.warning('the Moon Base rocket is not in this art pack')
    else:
        for name, piece in cutRocket(rocket).items():
            x, y, h, p, r, solid = Pieces[name]
            piece.reparentTo(scene)
            piece.setHpr(h, p, r)
            low, high = piece.getTightBounds(scene)
            piece.setPos(x - (low[0] + high[0]) / 2.0, y - (low[1] + high[1]) / 2.0, PillowZ - low[2])
            if solid:
                low, high = piece.getTightBounds(scene)
                wall = CollisionNode('dl_moon_wall')
                wall.addSolid(CollisionBox(Point3(low), Point3(high)))
                wall.setIntoCollideMask(ToontownGlobals.WallBitmask)
                scene.attachNewNode(wall)
            _addInside(piece)
    base_.removeNode()

    barriers = _stand(scene, 'phase_4/models/props/construction_sign', -89, -4, 90, 2.3)
    # the barriers come with a small sign between them; a bigger one stands in front instead
    for part in ('sign', 'post', 'sign_board', 'stand'):
        for np in barriers.findAllMatches('**/' + part):
            np.removeNode()
    _stand(scene, 'phase_6/models/golf/golf_construction_sign', -80, 7, 75, 6.8)
    for x, y in Cones:
        _stand(scene, 'phase_6/models/karting/cone', x, y, 0, 1.7)
    for x, y, z in StairSigns:
        _stand(scene, 'phase_6/models/golf/golf_construction_sign', x, y, 90, 3.6, z)
    for x, y, z in StairCones:
        _stand(scene, 'phase_6/models/karting/cone', x, y, 0, 1.7, z)
    return scene

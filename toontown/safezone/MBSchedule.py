"""When things happen at Moonbeam Base. Everything here is worked out from the district's clock alone, so every player and the server
agree without a message being sent. No drawing code: the server imports this too."""
import math
import random

from direct.distributed.ClockDelta import globalClockDelta

# ---- the rocket: a countdown, up, a while away among the stars, and back down
LaunchPeriod = 300.0        # one launch every five minutes
CountdownTime = 10.0
RiseTime = 11.0
AwayTime = 16.0
LandTime = 12.0
LaunchHeight = 330.0

# ---- the lift: (height, seconds waiting there, seconds to the next stop)
LiftGround = 0.2
LiftStops = ((LiftGround, 6.0, 5.0), (20.0, 5.0, 5.0), (40.0, 7.0, 5.0), (20.0, 5.0, 5.0))
LiftPeriod = sum(stop[1] + stop[2] for stop in LiftStops)

# ---- the rover's round
RoverSpeed = 5.0

# ---- shooting stars: one each period, and every third one comes down in a crater
StarPeriod = 40.0
StarFall = 2.4
StarLandsEvery = 3
StarSpots = ((24.0, -82.0, -1.6),
             (82.0, -52.0, -1.8),
             (-60.0, -9.0, -1.3),
             (-30.0, 30.0, -0.9),
             (22.0, 66.0, -1.3))

# ---- the low gravity crater: x, y, radius
BounceCrater = (-31.0, -71.0, 12.0)
BounceGravity = 16.0
NormalGravity = 32.174 * 2.0

LiftPosHpr = (15.724, 14.663, LiftGround, 313.0, 0.0, 0.0)


def now():
    """Seconds on the district's clock: the same number for everyone in it."""
    return globalClock.getFrameTime() - globalClockDelta.getDelta()


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def liftHeight(t):
    t %= LiftPeriod
    for i, (height, wait, travel) in enumerate(LiftStops):
        if t < wait:
            return height
        t -= wait
        if t < travel:
            return height + (LiftStops[(i + 1) % len(LiftStops)][0] - height) * ease(t / travel)
        t -= travel
    return LiftStops[0][0]


def rocketState(t):
    """(what it is doing, how far through that 0-1, height above the pad). The launch itself is at a whole number of periods."""
    t = (t + CountdownTime) % LaunchPeriod
    if t < CountdownTime:
        return 'countdown', t / CountdownTime, 0.0
    t -= CountdownTime
    if t < RiseTime:
        u = t / RiseTime
        return 'rise', u, LaunchHeight * u ** 2.6
    t -= RiseTime
    if t < AwayTime:
        return 'away', t / AwayTime, LaunchHeight
    t -= AwayTime
    if t < LandTime:
        u = t / LandTime
        return 'land', u, LaunchHeight * (1.0 - u) ** 2.6
    return 'ready', 0.0, 0.0


def starNumber(t):
    return int(t // StarPeriod)


def starLands(number):
    return number % StarLandsEvery == 0


def starSpot(number):
    return int(random.Random(number * 7919 + 13).random() * len(StarSpots))


def starPath(number):
    """Where the star starts and ends: down into its crater, or across the sky and away over the hills."""
    r = random.Random(number * 104729 + 7)
    a = r.random() * math.tau
    if starLands(number):
        x, y, z = StarSpots[starSpot(number)]
        return (x + 130 * math.cos(a), y + 130 * math.sin(a), 120.0), (x, y, z + 1.6)
    b = a + 1.7 + r.random() * 1.6
    return (170 * math.cos(a), 170 * math.sin(a), 135.0), (190 * math.cos(b), 190 * math.sin(b), 70.0)


def __makeRoverPath():
    """Once round the rocket, with a trip out along two of the paths and back."""
    def at(angle, radius):
        a = math.radians(angle)
        return radius * math.cos(a), radius * math.sin(a)
    pts = [at(278 + i * 4.0, 27.2) for i in range(int((527 - 278) / 4) + 1)]         # round to the Comet Court path
    for path, side in ((172, 1), (270, 1)):
        ux, uy = at(path, 1.0)
        for r, s in [(r, -2.3) for r in range(34, 86, 4)] + [(88, -1.6), (89.5, 0), (88, 1.6)] + [(r, 2.3) for r in range(82, 32, -4)]:
            pts.append((ux * r - uy * s, uy * r + ux * s))
        if path == 172:
            pts += [at(a, 27.2) for a in range(177, 266, 4)]
    for _ in range(3):                                                                # round the corners off
        n = len(pts)
        pts = [((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % n][0]) / 4.0, (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % n][1]) / 4.0) for i in range(n)]
    lengths = [0.0]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        lengths.append(lengths[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return pts, lengths


RoverPath, RoverLengths = __makeRoverPath()


def roverSpot(distance):
    distance %= RoverLengths[-1]
    lo, hi = 0, len(RoverPath)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if RoverLengths[mid] <= distance:
            lo = mid
        else:
            hi = mid
    a, b = RoverPath[lo], RoverPath[(lo + 1) % len(RoverPath)]
    u = (distance - RoverLengths[lo]) / max(0.001, RoverLengths[lo + 1] - RoverLengths[lo])
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


def roverPosH(t):
    d = t % (RoverLengths[-1] / RoverSpeed) * RoverSpeed
    x, y = roverSpot(d)
    x0, y0 = roverSpot(d - 1.2)
    x1, y1 = roverSpot(d + 1.2)
    return x, y, math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90.0

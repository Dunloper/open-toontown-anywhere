from panda3d.core import *
from . import DLMoonRocket, Playground
import random

class DLPlayground(Playground.Playground):

    def __init__(self, loader, parentFSM, doneEvent):
        Playground.Playground.__init__(self, loader, parentFSM, doneEvent)

    def enter(self, requestStatus):
        Playground.Playground.enter(self, requestStatus)
        self.__removeMoonRocket()
        try:
            self.moonRocket = DLMoonRocket.build(self.loader.geom)
        except Exception:
            # a teaser must never keep anyone out of the playground
            import traceback
            DLMoonRocket.notify.warning('could not build the rocket scene: ' + traceback.format_exc())

    def exit(self):
        self.__removeMoonRocket()
        Playground.Playground.exit(self)

    def __removeMoonRocket(self):
        if getattr(self, 'moonRocket', None) is not None:
            self.moonRocket.removeNode()
            self.moonRocket = None

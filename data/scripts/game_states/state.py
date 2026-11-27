import pygame
from data.scripts.timer import Timer
from .. import config
from abc import abstractmethod

class State:

    def __init__(self, game_handler):
        self.handler = game_handler
        self.requested_hitstop = False
        self.hitstop_timer = Timer(30, True)
        self.inputs = {}
        self.game_surf = pygame.Surface(config.GAME_SIZE)

    def update(self):
        self.update_inputs()

        self.hitstop_timer.update()
        if self.hitstop_timer.done:
            self.requested_hitstop = False

        if self.hitstop_timer.done:
            self.sub_update()

        self.handler.canvas.blit(self.game_surf, self.handler.get_game_pan())

    def request_hitstop(self, duration=None):
        if duration is not None:
            if not self.requested_hitstop or duration > self.hitstop_timer.duration:
                self.hitstop_timer.duration = duration

        if not self.requested_hitstop:
            self.requested_hitstop = True
            self.hitstop_timer.reset()

    def update_inputs(self):
        # Annoying condition cause of off by 1 errors.
        # On the frame right before hitstop, we already handle those inputs, so we ignore when hit stop frame == 0.
        # On the frame right after hitstop (just_finished == True), we want to add the previous inputs one last time.
        hitstop_condition = (not self.hitstop_timer.done or self.hitstop_timer.just_finished) and self.hitstop_timer.frame != 0

        if hitstop_condition:
            last_frame_pressed_inputs = self.inputs['pressed']  # Will error if freeze frame on first frame (cause inputs={})

        self.inputs = self.handler.inputs | {'game_mouse_pos': -self.handler.game_pan+pygame.Vector2(self.handler.inputs['mouse_pos'])}
        self.inputs['pressed'] = self.handler.inputs['pressed'].copy()  # So that handler input clear doesn't clear my inputs
        self.inputs['mouse_pos'] = 'good chance you meant game_mouse_pos. If you actually want mouse_pos then delete me. Im defined in state.py'

        # Remember pressed inputs and during hitstop
        if hitstop_condition:
            self.inputs['pressed'] |= last_frame_pressed_inputs

    @abstractmethod
    def sub_update(self):
        pass

#!/usr/bin/python
# -*- coding: latin-1 -*-

from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
from kivy.clock import Clock
from kivy.animation import Animation


class PokedoroScreen(Screen):
    Pomodoro_Time = StringProperty()

    def animate_finished_pomodoro_button(self, *args):
        anim = Animation(size=(125, 125), duration=0.5) + Animation(size=(75, 75), duration=0.5) + Animation(size=(75, 75), duration=0.5)
        anim.repeat = True
        anim.start(self.ids['finished_pomodoro_button'])

    def pause_pomodoro(self):
        self.GAME.current_pomodoro().pause_pomodoro()
        self.update_pomodoro_color()

    def update_pomodoro_color(self):
        if self.GAME.current_pomodoro().paused:
            self.ids['pomodoro'].color = 1, 0, 0, 1
        else:
            self.ids['pomodoro'].color = 0.1, 0.1, 0.1, 1

    def pomodoro_finished(self, *args):
        self.GAME.end_pomodoro()
        self.Pomodoro_Time = "End!"
        self.animate_finished_pomodoro_button()
        self.update_screen()
        self.clock.cancel()

    def finished_pomodoro_button(self, *args):
        if self.GAME.current_pomodoro().complete:
            if self.GAME.current_pomodoro().pause:
                self.manager.current = 'StartScreen'
            else:
                self.manager.current = 'NewPokemonScreen'
        else:
            if self.GAME.current_pomodoro().pause:
                self.manager.current = 'PokedexScreen'

    def update_screen(self, *args):
        self.ids['pomodoro'].text = self.Pomodoro_Time

    def update_time(self, *args):
        if self.GAME.current_pomodoro().complete:
            self.pomodoro_finished()
            self.clock.cancel()
        else:
            self.GAME.current_pomodoro().update_time()
            seconds = self.GAME.current_pomodoro().seconds
            m, s = divmod(seconds, 60)
            self.Pomodoro_Time = "%02d:%02d" % (m, s)
            self.update_screen()

    def pomodoro_sequence(self):
        self.ids['pomodoro_sequence'].text = str(self.GAME.pomodoro_run)

    def image_starting_pokemon(self):
        starting_pokemons_ids = [1, 4, 7, 25]
        source = 'screens/kv/img/starting/'
        pokemons = ['Bulba.png', 'Char.png', 'Squirtle.png', 'Pika.png']
        for i in range(4):
            if self.GAME.starting_pokemon.idx == starting_pokemons_ids[i]:
                self.ids['starting_pokemon'].source = source + pokemons[i]
                return True

    def start_pomodoro(self):
        self.clock = Clock.schedule_interval(self.update_time, 1)

    def update_arrow_button(self):
        if self.GAME.current_pomodoro().pause:
            self.ids['finished_pomodoro_button'].size = (125, 125)
        else:
            self.ids['finished_pomodoro_button'].size = (0, 0)

    def on_pre_enter(self):
        self.update_arrow_button()
        self.update_time()
        self.image_starting_pokemon()
        self.pomodoro_sequence()
        self.start_pomodoro()
        self.update_pomodoro_color()

    def on_leave(self):
        Animation.cancel_all(self.ids['finished_pomodoro_button'])
        self.update_arrow_button()
        self.clock.cancel()

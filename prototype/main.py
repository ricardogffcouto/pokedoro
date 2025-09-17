#!/usr/bin/python
# -*- coding: latin-1 -*-
from screens.NewUserScreen import NewUserScreen
from screens.PokedoroScreen import PokedoroScreen
from screens.NewPokemonScreen import NewPokemonScreen
from screens.PokedexScreen import PokedexScreen
from screens.StartScreen import StartScreen
from screens.ErrorScreen import ErrorScreen
from lib.core import User

import os
import sys
from kivy.lang import Builder
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, CardTransition


class PokedoroApp(App):
    def send_message(self, msg):
        pass

    def setup_game(self, root):
        self.game_user = User()

        for screen in root.screens:
            screen.GAME = self.game_user

        if self.game_user.starting_pokemon is not None:

            if len(self.game_user.pomodoros) > 0:

                if self.game_user.current_pomodoro().complete:
                    root.current = 'StartScreen'
                else:
                    if self.game_user.current_pomodoro().paused:
                        root.current = 'StartScreen'
                        self.game_user.delete_last_pomodoro_on_start()
                    else:
                        root.current = 'PokedoroScreen'
            else:
                root.current = 'StartScreen'
        else:
            root.current = 'NewUserScreen'

        return True


    def setup_gui(self):
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/Global.kv'))
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/NewUserScreen.kv'))
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/StartScreen.kv'))
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/PokedoroScreen.kv'))
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/NewPokemonScreen.kv'))
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/PokedexScreen.kv'))
        Builder.load_file(os.path.join(os.path.dirname(__file__), 'screens/kv/ErrorScreen.kv'))
        sm = ScreenManager(transition=CardTransition())
        screens =  [
            # TestScreen(name="TestScreen"),
            NewUserScreen(name="NewUserScreen"),
            StartScreen(name="StartScreen"),
            PokedoroScreen(name="PokedoroScreen"),
            NewPokemonScreen(name="NewPokemonScreen"),
            PokedexScreen(name="PokedexScreen"),
            ErrorScreen(name="ErrorScreen")
        ]

        for screen in screens:
            sm.add_widget(screen)
        return sm

    def build(self):
        root = self.setup_gui()
        self.setup_game(root)
        return root

    def on_stop(self):
        self.game_user.save()
        return True

    def on_pause(self):
        self.game_user.save()
        return True

    def on_resume(self):
        pass


if __name__ == "__main__":
    PokedoroApp().run()

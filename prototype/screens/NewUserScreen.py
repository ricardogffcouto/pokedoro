#!/usr/bin/python
# -*- coding: latin-1 -*-

from kivy.uix.screenmanager import Screen


class NewUserScreen(Screen):

    def new_game(self, *args):
        self.GAME.name = self.ids['user_name'].text
        self.GAME.insert_starting_pokemon(self.starting_pokemon_id())
        self.GAME.save()
        self.manager.current = 'StartScreen'

    def starting_pokemon_id(self):
        pokemons = ['Bulba.png', 'Char.png', 'Squirtle.png', 'Pika.png']
        pokeid = self.ids['topbarpokemon'].ids['starting_pokemon']
        current_poke = pokeid.source.split("/")[4]
        for i in range(0, 4):
            if pokemons[i] == current_poke:
                return i

    def change_starting_pokemon(self, *args):
        source = 'screens/kv/img/starting/'
        pokemons = ['Bulba.png', 'Char.png', 'Squirtle.png', 'Pika.png']
        pokeid = self.ids['topbarpokemon'].ids['starting_pokemon']
        current_poke = pokeid.source.split("/")[4]
        for i in range(0, 4):
            if pokemons[i] == current_poke:
                if i == 3:
                    pokeid.source = source + pokemons[0]
                else:
                    pokeid.source = source + pokemons[i + 1]
                return True

    def maximum_size(self, text_input, *args):
        text_width = text_input._get_text_width(
            text_input.text,
            text_input.tab_width,
            text_input._label_cached
        )
        text_input.padding_x = (text_input.width - text_width) / 2
        if len(self.ids['user_name'].text) >= 15:
            self.ids['user_name'].text = self.ids['user_name'].text[:-1]

    def on_enter(self):
        pass

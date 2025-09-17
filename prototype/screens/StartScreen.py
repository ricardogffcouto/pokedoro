#!/usr/bin/python
# -*- coding: latin-1 -*-

from lib.core import User
from kivy.uix.screenmanager import Screen


class StartScreen(Screen):

    def new_pomodoro(self, *args):
        self.GAME.new_pomodoro()
        self.manager.current = 'PokedoroScreen'

    def new_pause(self, *args):
        self.GAME.new_pause()
        self.manager.current = 'PokedoroScreen'

    def open_pokedex(self, *args):
        self.manager.current = 'PokedexScreen'

    def image_starting_pokemon(self):
        starting_pokemons_ids = [1, 4, 7, 25]
        pokeid = self.ids['topbarpokemon'].ids['starting_pokemon']
        source = 'screens/kv/img/starting/'
        pokemons = ['Bulba.png', 'Char.png', 'Squirtle.png', 'Pika.png']
        for i in range(4):
            if self.GAME.starting_pokemon.idx == starting_pokemons_ids[i]:
                pokeid.source = source + pokemons[i]
                return True

    def starting_text(self):
        self.ids['welcome_message'].text = 'Hello ' + self.GAME.name + '!'
        self.ids['pokemons'].text = self.amount_of_pokemons()
        self.ids['level'].text = 'Level: ' + str(self.GAME.level())

    def amount_of_pokemons(self):
        owned_pokemons = self.GAME.how_many_owned_pokemons()
        total_pokemons = len(self.GAME.pokedex)
        return str(owned_pokemons) + '/' + str(total_pokemons) + ' (' + str(owned_pokemons * 100 / total_pokemons) + '%)'

    def update_screen(self, *args):
        self.image_starting_pokemon()
        self.starting_text()

    def on_enter(self):
        self.update_screen()

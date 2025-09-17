#!/usr/bin/python
# -*- coding: latin-1 -*-

from kivy.uix.screenmanager import Screen
from kivy.animation import Animation

class NewPokemonScreen(Screen):

    def update_screen(self, *args):
        self.won_pokemon()

    def won_pokemon(self, *args):

        pokemon = self.GAME.last_won[1]
        source = 'screens/kv/img/pokemons/' + '%0*d' % (3, pokemon.idx) + '.png'
        name = '#' + '%0*d' % (3, pokemon.idx) + ' ' + pokemon.name
        rarity = pokemon.rarity_str()

        self.ids['pokemon_name'].text = name
        self.ids['pokemon_rarity'].text = rarity
        self.ids['pokemon_img'].source = source
        self.ids['pokemon_type1'].source = 'screens/kv/img/poketypes/' + pokemon.types[0] + '.png'
        if len(pokemon.types) > 1:
            if pokemon.types[1] != '':
                self.ids['pokemon_type2'].source = 'screens/kv/img/poketypes/' + pokemon.types[1] + '.png'
                self.ids['pokemon_type2'].size_hint_y = 0.05
        else:
            self.ids['pokemon_type2'].size_hint_y = 0

        print pokemon.types[0]
        print name

    def go_to_start(self, *args):
        self.manager.current = 'StartScreen'

    def open_pokedex(self, *args):
        self.manager.current = 'PokedexScreen'

    def on_pre_enter(self):
        self.update_screen()

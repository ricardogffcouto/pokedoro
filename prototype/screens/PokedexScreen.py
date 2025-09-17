#!/usr/bin/python
# -*- coding: latin-1 -*-

from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
from kivy.animation import Animation
from kivy.uix.image import Image


class PokemonDex(Image):
    pokemon_source = StringProperty()
    has_times = StringProperty()
    times = StringProperty()
    name = StringProperty()
    is_owned = StringProperty()


class PokedexScreen(Screen):
    Pomodoro_Time = StringProperty()

    def update_screen(self, *args):
        pass
        # self.ids['pomodoro'].text = self.Pomodoro_Time

    def go_to_start(self, *args):
        if len(self.GAME.pomodoros) > 0:
            if self.GAME.current_pomodoro().complete:
                self.manager.current = 'StartScreen'
            else:
                self.manager.current = 'PokedoroScreen'
        else:
            self.manager.current = 'StartScreen'
        self.animate_last_pokemon_won(False)

    def animate_last_pokemon_won(self, *args):
        start = args[0]
        obj = self.last_pokemon_widget

        if start:
            anim = Animation(size=(125 * 2, 150 * 2), duration=0.5) + Animation(size=(125 * 1.5, 150 * 1.5), duration=0.5)
            anim.repeat = True
            anim.start(obj)
        else:
            Animation.cancel_all(obj)
            obj.size = (125 * 1.5, 150 * 1.5)

    def prev_pokedex(self):
        total_pokedex_pages = self.total_pokedex_pages()
        if total_pokedex_pages == 1:
            return True
        self.pokedex_page -= 1
        if self.pokedex_page == 0:
            self.pokedex_page = total_pokedex_pages
        self.animate_last_pokemon_won(False)
        self.create_pokedex()

    def total_pokedex_pages(self):
        if self.owned_pokedex_view:
            pokemon_list =  [x for x in self.GAME.pokedex if x.owned >= 1]
        else:
            pokemon_list = self.GAME.pokedex
        total_pokedex_pages = len(pokemon_list) / self.pokemons_per_page + 1
        return total_pokedex_pages

    def next_pokedex(self):
        total_pokedex_pages = self.total_pokedex_pages()
        if total_pokedex_pages == 1:
            return True
        self.pokedex_page += 1
        if self.pokedex_page > total_pokedex_pages:
            self.pokedex_page = 1
        self.animate_last_pokemon_won(False)
        self.create_pokedex()

    def switch_view(self, owned_view = None):
        if owned_view is not None:
            self.owned_pokedex_view = not owned_view

        if self.owned_pokedex_view:
            self.owned_pokedex_view = False
            self.pokedex_page = None
            self.ids['switch_view'].source = 'screens/kv/img/starting/Mini_pokedex_verde.png'
        else:
            self.owned_pokedex_view = True
            self.pokedex_page = 1
            self.ids['switch_view'].source = 'screens/kv/img/starting/Mini_pokedex.png'
        self.create_pokedex()

    def create_pokedex(self, *args):
        pokemon_dex_objects = [x for x in self.ids['pokedex'].children if isinstance(x, PokemonDex)]

        if self.owned_pokedex_view:
            pokemon_list =  [x for x in self.GAME.pokedex if x.owned >= 1]
        else:
            pokemon_list = self.GAME.pokedex

        self.pokemons_per_page = self.cols * self.rows

        if len(pokemon_dex_objects) == 0:
            for i in range(self.pokemons_per_page):
                new_pokemon = PokemonDex()
                possible_x = [0.8, 0.5, 0.2]
                possible_y = [0.35, 0.6, 0.85]
                new_pokemon.pos_hint = {'center_x': possible_x[i % self.cols], 'center_y': possible_y[i / self.cols]}
                self.ids['pokedex'].add_widget(new_pokemon)
                i += 1

            pokemon_dex_objects = [x for x in self.ids['pokedex'].children if isinstance(x, PokemonDex)]

        if self.pokedex_page is None:
            i = 0
            for pokemon in pokemon_list:
                if pokemon.idx == self.last_pokemon_won_id:
                    self.pokedex_page = (i / self.pokemons_per_page) + 1
                    break
                i += 1

        for i in range(self.pokemons_per_page):
            try:
                idx = self.pokedex_page * self.pokemons_per_page - self.pokemons_per_page + i
                pokemon = pokemon_list[idx]
                source = '%0*d' % (3, pokemon.idx) + '.png'
                name = '#' + '%0*d' % (3, pokemon.idx) + ' ' + pokemon.name
                if pokemon.owned > 0:
                    has_times = 'x'
                    times = str(pokemon.owned)
                    is_owned = 'Green.png'
                else:
                    has_times = ''
                    times = ''
                    is_owned = 'Red.png'

                new_pokemon = pokemon_dex_objects[i]
                new_pokemon.pokemon_source = source
                new_pokemon.has_times = has_times
                new_pokemon.times = times
                new_pokemon.name = name
                new_pokemon.is_owned = is_owned

                self.last_pokemon_widget = new_pokemon
                self.animate_last_pokemon_won(False)

                if pokemon.idx == self.last_pokemon_won_id:
                    self.animate_last_pokemon_won(True)

                pokemon_dex_objects[i].size = (125 * 1.5, 150 * 1.5)
            except:  # Last page
                for x in range(self.pokemons_per_page - i):
                    self.last_pokemon_widget = pokemon_dex_objects[i + x]
                    self.hide_pokedex_entry()


    def hide_pokedex_entry(self):
        self.animate_last_pokemon_won(False)
        self.last_pokemon_widget.size = (0, 0)
        self.last_pokemon_widget.has_times = ""
        self.last_pokemon_widget.times = ""
        self.last_pokemon_widget.name = ""

    def on_pre_enter(self):
        if self.GAME.last_won is not None:
            self.last_pokemon_won_id = self.GAME.last_won[1].idx
        else:
            self.last_pokemon_won_id = self.GAME.starting_pokemon.idx
        self.pokedex_page = None
        self.cols = 3
        self.rows = 3
        self.switch_view(owned_view = False)
        self.pokemons_per_page = self.cols * self.rows
        self.create_pokedex(self.GAME.pokedex)

    def on_leave(self):
        pokemon_dex_objects = [x for x in self.ids['pokedex'].children if isinstance(x, PokemonDex)]
        for obj in pokemon_dex_objects:
            Animation.cancel_all(obj)

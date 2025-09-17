import datetime
import csv
import random
import json


class Pokemon(object):
    """docstring for Pokemon"""
    def __str__(self):
        return str(self.idx) + ";" + self.name + ";" + self.types_str() + ";" +  self.evolution_str() + ";" + self.evolves_to_str() + ";" + self.rarity_str()

    def evolves_to_str(self):
        try:
            return str(self.evolves_to.idx)
        except:
            return ''

    def types_str(self):
        s = ''
        for t in self.types:
            s += str(t) + ','
        return s

    def evolution_str(self):
        if self.evolution == 0:
            return 'Base'
        else:
            return 'Evolution'

    def rarity_str(self):
        if self.rarity == 1:
            return 'Common'
        elif self.rarity == 2:
            return 'Rare'
        else:
            return 'Very Rare'

    def __init__(self, idx, name, types, evolution, evolves_to, rarity, gender = None, owned = 0):
        self.idx = idx
        self.name = name
        self.types = types  # Pokemon types, just for fun
        self.evolution = evolution  # What evolution it is (1, 2, 3...)
        self.evolves_to = evolves_to  # To what Pokemon it evolves (By ID)
        self.rarity = rarity  # Rarity of getting Pokemon
        self.owned = owned


class Powerup(object):

    def name(self):
        if self.idx == 0:
            return 'Evolution Potion - Evolve Pokemon'
        elif self.idx == 1:
            return 'Pokeball - Choose any common Pokemon'
        elif self.idx == 2:
            return 'Love plant - Change Gender'
        elif self.idx == 3:
            return 'Swaperoo - Swap any Pokemon by a Random one'

    def __init__(self, idx = None):
        if idx is None:
            idx = random.randint(0, 3)
        self.idx = idx

        self.name = "Powerup"


class Pomodoro(object):
    def update_time(self, *args):
        if self.paused:
            return True

        elapsed_time = (datetime.datetime.now() - self.start_time).total_seconds()

        elapsed_time = elapsed_time - self.paused_time_seconds

        self.seconds = max(self.minutes * 60 - round(elapsed_time, 0), 0)
        if self.seconds <= 0:
            self.complete = True

    def pause_pomodoro(self, *args):
        if self.paused:
            self.paused = False
            elapsed_paused_time = (datetime.datetime.now() - self.paused_time).total_seconds()
            self.paused_time_seconds += elapsed_paused_time
        else:
            self.paused = True
            self.paused_time = datetime.datetime.now()

    def __init__(self, start_time = None, minutes = None, complete = None, pause = False, paused = False, paused_time = 0, paused_time_seconds = 0):

        if start_time is None:
            start_time = datetime.datetime.now()
        self.start_time = start_time

        if minutes is None:
            if not pause:
                minutes = 25
            else:
                minutes = 5
        self.minutes = minutes

        self.seconds = self.minutes * 60

        self.complete = complete

        self.pause = pause

        self.paused = paused

        self.paused_time = paused_time

        self.paused_time_seconds = paused_time_seconds


class User(object):

    def load(self):
        f = open('pokedorouser.pok', 'rb')
        tmp_dict = json.loads(f)
        f.close()

        self.__dict__.update(tmp_dict)

    def save(self):
        f = open('pokedorouser.pok', 'wb')
        print self.__dict__
        json.dumps(self.__dict__, f)
        f.close()

    def level(self):
        owned_pokemons = self.how_many_owned_pokemons()
        total_pokemons = len(self.pokedex)
        completion = (owned_pokemons * 10) / total_pokemons + 1
        return completion

    def how_many_owned_pokemons(self):
        return len([x for x in self.pokedex if x.owned > 0])

    def new_pomodoro(self):
        self.pomodoros.append(Pomodoro())
        self.new_pomodoro_run_update()

    def delete_last_pomodoro_on_start(self):
        if len(self.pomodoros) > 0:
            if self.current_pomodoro().paused:
                del self.pomodoros[-1]
                self.new_pomodoro_run_update()

    def new_pause(self):
        self.pomodoros.append(Pomodoro(pause=True))
        self.new_pomodoro_run_update()

    def current_pomodoro(self):
        return self.pomodoros[-1]

    def last_working_pomodoros(self):
        return [x for x in self.pomodoros if not x.pause and x.complete]

    def end_pomodoro(self):
        self.current_pomodoro().complete = True
        if not self.current_pomodoro().pause:
            self.won_from_ending_pomodoro()

    def new_pomodoro_run_update(self):
        last_pomodoros = self.last_working_pomodoros()
        if len(last_pomodoros) > 1:
            if not self.current_pomodoro().pause:
                elapsed_time = self.current_pomodoro().start_time - last_pomodoros[-1].start_time
                minutes = elapsed_time.total_seconds() / 60

                if minutes >= 60:
                    self.pomodoro_run = 0
                else:
                    self.pomodoro_run += 1

    def won_from_ending_pomodoro(self):
        # prob_of_powerup = 0  # Implement later
        # if random.random() <= prob_of_powerup:
        #     self.last_won = [0, Powerup()]

        if self.pomodoro_run > 0 and self.pomodoro_run % 4 == 0:
            prob_rarity_1 = 0.2
        else:
            prob_rarity_1 = 0.9

        rarity_prob = random.random()

        if rarity_prob <= prob_rarity_1:
            rarity = 1
        else:
            rarity = random.randint(2, 3)

        pokemon = random.choice([x for x in self.pokedex if x.rarity == rarity])

        pokemon.owned += 1

        self.last_won = [1, pokemon]

    def insert_starting_pokemon(self, selected):
        starting_pokemons_ids = [1, 4, 7, 25]
        starting_pokemon_id = starting_pokemons_ids[selected]
        pokemon = [x for x in self.pokedex if x.idx == starting_pokemon_id]
        pokemon[0].owned += 1
        self.starting_pokemon = pokemon[0]

    def __init__(self, name = None, starting_pokemon = None, pokedex = None, pomodoros = None, last_won = None, pomodoro_run = 0):

        def first_import_pokemons():
            pokedex = []

            with open('pokedex.csv', 'rb') as csvfile:
                spamreader = csv.reader(csvfile, delimiter=';', quotechar='|')
                evolution = 1
                for row in spamreader:
                    idx = int(row[0])
                    name = row[1]
                    types = row[2].split(",")
                    types = [w.replace('[', '') for w in types]
                    types = [w.replace(']', '') for w in types]
                    evolution = int(row[3])
                    evolves_to = row[4].split(",")
                    evolves_to = [w.replace('[', '') for w in evolves_to]
                    evolves_to = [w.replace(']', '') for w in evolves_to]
                    rarity = int(row[5])

                    pokemon = Pokemon(idx = idx, name = name, types = types, evolution = evolution, evolves_to = evolves_to, rarity = rarity)

                    pokedex.append(pokemon)

            return pokedex

        if name is None:
            name = ''
        self.name = name

        if pomodoros is None:
            pomodoros = []
        self.pomodoros = pomodoros

        if pokedex is None:
            pokedex = first_import_pokemons()
        self.pokedex = pokedex

        self.last_won = last_won

        self.pomodoro_run = pomodoro_run

        self.starting_pokemon = starting_pokemon

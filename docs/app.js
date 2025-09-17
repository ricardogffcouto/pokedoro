const SCREENS = ['new-user', 'start', 'timer', 'new-pokemon', 'pokedex'];
const STARTERS = [
  { idx: 1, image: 'Bulba.png', name: 'Bulbasaur' },
  { idx: 4, image: 'Char.png', name: 'Charmander' },
  { idx: 7, image: 'Squirtle.png', name: 'Squirtle' },
  { idx: 25, image: 'Pika.png', name: 'Pikachu' }
];

const DOM = {};
let pokedexData = [];
let game = null;
let viewState = { page: 1, ownedOnly: false };
let starterIndex = 3; // default Pikachu like the original
let timerInterval = null;

function cacheDom() {
  SCREENS.forEach((name) => {
    DOM[name] = document.querySelector(`[data-screen="${name}"]`);
  });
  DOM.app = document.getElementById('app');
  DOM.startingPokemonNewUser = document.getElementById('new-user-starting-pokemon');
  DOM.cyclePokemonButton = document.getElementById('cycle-starting-pokemon');
  DOM.cyclePokemonLabel = document.getElementById('cycle-starting-pokemon-label');
  DOM.userNameInput = document.getElementById('user-name-input');
  DOM.startGameButton = document.getElementById('start-game-button');
  DOM.startStartingPokemon = document.getElementById('start-starting-pokemon');
  DOM.welcomeMessage = document.getElementById('welcome-message');
  DOM.pokemonCount = document.getElementById('pokemon-count');
  DOM.playerLevel = document.getElementById('player-level');
  DOM.startWorkButton = document.getElementById('start-work-button');
  DOM.startBreakButton = document.getElementById('start-break-button');
  DOM.openPokedexFromStart = document.getElementById('open-pokedex-from-start');
  DOM.timerDisplay = document.getElementById('timer-display');
  DOM.timerScreen = DOM['timer'];
  DOM.timerFinishButton = document.getElementById('timer-finish-button');
  DOM.timerFinishImage = document.getElementById('timer-finish-image');
  DOM.timerPokemonButton = document.getElementById('timer-pause-button');
  DOM.timerPokemonImage = document.getElementById('timer-pokemon-image');
  DOM.timerStopButton = document.getElementById('timer-stop-button');
  DOM.pomodoroRun = document.getElementById('pomodoro-run');
  DOM.timerContent = DOM['timer'].querySelector('.timer-content');
  DOM.newPokemonImage = document.getElementById('new-pokemon-image');
  DOM.newPokemonName = document.getElementById('new-pokemon-name');
  DOM.newPokemonRarity = document.getElementById('new-pokemon-rarity');
  DOM.newPokemonType1 = document.getElementById('new-pokemon-type1');
  DOM.newPokemonType2 = document.getElementById('new-pokemon-type2');
  DOM.newPokemonToStart = document.getElementById('new-pokemon-to-start');
  DOM.newPokemonToPokedex = document.getElementById('new-pokemon-to-pokedex');
  DOM.pokedexGrid = document.getElementById('pokedex-grid');
  DOM.pokedexEntries = document.getElementById('dex-entries');
  DOM.pokedexPrev = document.getElementById('pokedex-prev');
  DOM.pokedexNext = document.getElementById('pokedex-next');
  DOM.pokedexToStart = document.getElementById('pokedex-to-start');
  DOM.pokedexSwitch = document.getElementById('pokedex-switch');
  DOM.pokedexSwitchImage = document.getElementById('pokedex-switch-image');
}

function showScreen(name) {
  SCREENS.forEach((screen) => {
    DOM[screen].classList.toggle('active', screen === name);
  });
  if (name === 'start') {
    renderStartScreen();
  } else if (name === 'timer') {
    renderTimerScreen();
  } else if (name === 'new-pokemon') {
    renderNewPokemonScreen();
  } else if (name === 'pokedex') {
    renderPokedex();
  } else if (name === 'new-user') {
    updateStarterDisplay();
  }
}

async function loadPokedex() {
  const response = await fetch('assets/pokedex.csv');
  const text = await response.text();
  pokedexData = parsePokedexCsv(text);
}

function parsePokedexCsv(text) {
  return text
    .trim()
    .split(/\r?\n/)
    .map((line) => {
      const [idxStr, name, typesStr, evolutionStr, evolvesToStr, rarityStr] = line.split(';');
      const idx = Number(idxStr.trim());
      const types = typesStr
        .replace('[', '')
        .replace(']', '')
        .split(',')
        .map((t) => t.trim())
        .filter((t) => t.length > 0);
      const evolution = Number(evolutionStr.trim());
      const evolvesTo = evolvesToStr
        .replace('[', '')
        .replace(']', '')
        .split(',')
        .map((t) => t.trim())
        .filter((t) => t.length > 0)
        .map(Number);
      const rarity = Number(rarityStr.trim());
      return { idx, name, types, evolution, evolvesTo, rarity, owned: 0 };
    });
}

function saveGame() {
  if (!game) return;
  const snapshot = {
    name: game.name,
    startingPokemon: game.startingPokemon,
    pokedex: game.pokedex.map(({ idx, owned }) => ({ idx, owned })),
    pomodoroRun: game.pomodoroRun,
    lastWorkStart: game.lastWorkStart,
    lastPokemonWonId: game.lastPokemonWonId,
  };
  localStorage.setItem('pokedoroGame', JSON.stringify(snapshot));
}

function loadGame() {
  const stored = localStorage.getItem('pokedoroGame');
  if (!stored) return;
  try {
    const data = JSON.parse(stored);
    const pokedex = pokedexData.map((pokemon) => {
      const storedPokemon = (data.pokedex || []).find((p) => p.idx === pokemon.idx);
      return { ...pokemon, owned: storedPokemon ? storedPokemon.owned : 0 };
    });
    game = {
      name: data.name || '',
      startingPokemon: data.startingPokemon || STARTERS[0].idx,
      pokedex,
      pomodoroRun: data.pomodoroRun || 0,
      lastWorkStart: data.lastWorkStart || null,
      lastPokemonWonId: data.lastPokemonWonId || data.startingPokemon || STARTERS[0].idx,
      activeTimer: null,
      lastWon: null,
    };
  } catch (error) {
    console.error('Failed to load saved game', error);
  }
}

function updateStarterDisplay() {
  const starter = STARTERS[starterIndex];
  const imagePath = `assets/img/starting/${starter.image}`;
  DOM.startingPokemonNewUser.src = imagePath;
  if (DOM.cyclePokemonLabel) {
    DOM.cyclePokemonLabel.textContent = starter.name;
  }
}

function starterImageFor(idx) {
  const starter = STARTERS.find((item) => item.idx === idx);
  return starter ? `assets/img/starting/${starter.image}` : `assets/img/starting/Pika.png`;
}

function createNewGame(name, starterIdx) {
  const pokedex = pokedexData.map((pokemon) => ({ ...pokemon, owned: pokemon.idx === starterIdx ? 1 : 0 }));
  game = {
    name,
    startingPokemon: starterIdx,
    pokedex,
    pomodoroRun: 0,
    lastWorkStart: null,
    lastPokemonWonId: starterIdx,
    activeTimer: null,
    lastWon: null,
  };
  viewState = { page: 1, ownedOnly: false };
  saveGame();
}

function bindEvents() {
  DOM.cyclePokemonButton.addEventListener('click', () => {
    starterIndex = (starterIndex + 1) % STARTERS.length;
    updateStarterDisplay();
  });

  DOM.startGameButton.addEventListener('click', () => {
    const name = DOM.userNameInput.value.trim() || 'Trainer';
    const starterIdx = STARTERS[starterIndex].idx;
    createNewGame(name, starterIdx);
    showScreen('start');
  });

  DOM.startWorkButton.addEventListener('click', () => {
    if (!game) return;
    startPomodoro('work');
  });

  DOM.startBreakButton.addEventListener('click', () => {
    if (!game) return;
    startPomodoro('break');
  });

  DOM.openPokedexFromStart.addEventListener('click', () => {
    if (!game) return;
    viewState.page = 1;
    showScreen('pokedex');
  });

  DOM.timerPokemonButton.addEventListener('click', () => {
    if (!game || !game.activeTimer) return;
    toggleTimerPause();
  });

  if (DOM.timerStopButton) {
    DOM.timerStopButton.addEventListener('click', stopActivePomodoro);
  }

  DOM.timerFinishButton.addEventListener('click', () => {
    if (!game || !game.activeTimer) return;
    if (game.activeTimer.type === 'break') {
      if (game.activeTimer.complete) {
        game.activeTimer = null;
        saveGame();
        showScreen('start');
      } else {
        showScreen('pokedex');
      }
    } else if (game.activeTimer.complete) {
      showScreen('new-pokemon');
    }
  });

  DOM.newPokemonToStart.addEventListener('click', () => {
    showScreen('start');
  });

  DOM.newPokemonToPokedex.addEventListener('click', () => {
    showScreen('pokedex');
  });

  DOM.pokedexPrev.addEventListener('click', () => {
    changePokedexPage(-1);
  });

  DOM.pokedexNext.addEventListener('click', () => {
    changePokedexPage(1);
  });

  DOM.pokedexToStart.addEventListener('click', () => {
    if (game && game.activeTimer && !game.activeTimer.complete) {
      showScreen('timer');
    } else {
      showScreen('start');
    }
  });

  DOM.pokedexSwitch.addEventListener('click', () => {
    viewState.ownedOnly = !viewState.ownedOnly;
    viewState.page = 1;
    DOM.pokedexSwitchImage.src = viewState.ownedOnly
      ? 'assets/img/starting/Mini_pokedex.png'
      : 'assets/img/starting/Mini_pokedex_verde.png';
    renderPokedex();
  });
}

function startPomodoro(type) {
  const now = Date.now();
  if (type === 'work') {
    if (game.lastWorkStart) {
      const elapsedMinutes = (now - game.lastWorkStart) / 60000;
      if (elapsedMinutes >= 60) {
        game.pomodoroRun = 0;
      } else {
        game.pomodoroRun += 1;
      }
    } else {
      game.pomodoroRun = 0;
    }
    game.lastWorkStart = now;
  }

  game.activeTimer = {
    type,
    duration: type === 'work' ? 25 * 60 : 5 * 60,
    startTime: now,
    paused: false,
    pausedAt: null,
    totalPaused: 0,
    complete: false,
  };
  saveGame();
  startTimerInterval();
  showScreen('timer');
}

function startTimerInterval() {
  if (timerInterval) {
    clearInterval(timerInterval);
  }
  timerInterval = setInterval(() => {
    if (!game || !game.activeTimer) return;
    if (!game.activeTimer.complete) {
      updateTimer();
    }
  }, 1000);
  updateTimer();
}

function stopTimerInterval() {
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }
}

function updateTimer() {
  if (!game || !game.activeTimer) return;
  const timer = game.activeTimer;
  if (timer.complete) {
    renderTimerScreen();
    return;
  }

  const remaining = getRemainingSeconds(timer);
  if (remaining <= 0) {
    timer.complete = true;
    saveGame();
    handleTimerCompletion();
  } else {
    renderTimerScreen(remaining);
  }
}

function getRemainingSeconds(timer) {
  const now = Date.now();
  let elapsed = now - timer.startTime - (timer.totalPaused || 0);
  if (timer.paused && timer.pausedAt) {
    elapsed -= now - timer.pausedAt;
  }
  const remainingMs = timer.duration * 1000 - elapsed;
  return Math.max(0, Math.ceil(remainingMs / 1000));
}

function toggleTimerPause() {
  const timer = game.activeTimer;
  if (!timer) return;
  if (timer.paused) {
    const now = Date.now();
    timer.totalPaused += now - (timer.pausedAt || now);
    timer.paused = false;
    timer.pausedAt = null;
  } else {
    timer.paused = true;
    timer.pausedAt = Date.now();
  }
  saveGame();
  renderTimerScreen();
}

function handleTimerCompletion() {
  stopTimerInterval();
  renderTimerScreen();
  if (game.activeTimer.type === 'work') {
    const pokemon = awardPokemon();
    game.lastWon = pokemon;
    game.activeTimer = null;
    saveGame();
    showScreen('new-pokemon');
  } else {
    game.activeTimer = null;
    saveGame();
    showScreen('start');
  }
}

function renderStartScreen() {
  if (!game) return;
  DOM.welcomeMessage.textContent = `Hello ${game.name}!`;
  const owned = game.pokedex.filter((p) => p.owned > 0).length;
  const total = game.pokedex.length;
  const percentage = Math.floor((owned * 100) / total) || 0;
  DOM.pokemonCount.textContent = `${owned}/${total} (${percentage}%)`;
  const level = Math.floor((owned * 10) / total) + 1;
  DOM.playerLevel.textContent = `Level: ${level}`;
  DOM.startStartingPokemon.src = starterImageFor(game.startingPokemon);
}

function renderTimerScreen(remainingSeconds) {
  if (!game || !game.activeTimer) {
    DOM.timerDisplay.textContent = '00:00';
    DOM.timerFinishButton.classList.remove('visible');
    DOM.timerFinishButton.classList.remove('hidden');
    DOM.timerContent.classList.remove('timer-paused');
    return;
  }

  const timer = game.activeTimer;
  const seconds = typeof remainingSeconds === 'number' ? remainingSeconds : getRemainingSeconds(timer);
  if (timer.complete && timer.type === 'work') {
    DOM.timerDisplay.textContent = 'End!';
  } else if (timer.complete && timer.type === 'break') {
    DOM.timerDisplay.textContent = 'End!';
  } else {
    DOM.timerDisplay.textContent = formatTime(seconds);
  }

  DOM.timerPokemonImage.src = starterImageFor(game.startingPokemon);
  DOM.pomodoroRun.textContent = game.pomodoroRun;
  DOM.timerContent.classList.toggle('timer-paused', timer.paused);

  if (timer.type === 'break') {
    DOM.timerFinishButton.classList.remove('visible');
    DOM.timerFinishButton.classList.add('hidden');
  } else {
    DOM.timerFinishButton.classList.remove('hidden');
    DOM.timerFinishButton.classList.toggle('visible', timer.complete);
  }
}

function stopActivePomodoro() {
  if (!game) {
    showScreen('start');
    return;
  }

  if (game.activeTimer) {
    if (game.activeTimer.type === 'work') {
      game.lastWorkStart = null;
      game.pomodoroRun = 0;
    }
    game.activeTimer = null;
    stopTimerInterval();
    saveGame();
  }

  renderTimerScreen();
  showScreen('start');
}

function formatTime(seconds) {
  const m = Math.floor(seconds / 60)
    .toString()
    .padStart(2, '0');
  const s = (seconds % 60).toString().padStart(2, '0');
  return `${m}:${s}`;
}

function awardPokemon() {
  if (!game) return null;
  const run = game.pomodoroRun;
  const probRarity1 = run > 0 && run % 4 === 0 ? 0.2 : 0.9;
  const rarityRoll = Math.random();
  let rarity;
  if (rarityRoll <= probRarity1) {
    rarity = 1;
  } else {
    rarity = Math.random() < 0.5 ? 2 : 3;
  }
  let candidates = game.pokedex.filter((pokemon) => pokemon.rarity === rarity);
  if (candidates.length === 0) {
    candidates = game.pokedex;
  }
  const pokemon = randomChoice(candidates);
  pokemon.owned += 1;
  game.lastPokemonWonId = pokemon.idx;
  saveGame();
  return pokemon;
}

function randomChoice(array) {
  return array[Math.floor(Math.random() * array.length)];
}

function renderNewPokemonScreen() {
  if (!game || !game.lastPokemonWonId) return;
  const pokemon = game.pokedex.find((p) => p.idx === game.lastPokemonWonId);
  if (!pokemon) return;
  DOM.newPokemonImage.src = `assets/img/pokemons/${formatPokemonNumber(pokemon.idx)}.png`;
  DOM.newPokemonName.textContent = `#${formatPokemonNumber(pokemon.idx)} ${pokemon.name}`;
  DOM.newPokemonRarity.textContent = rarityLabel(pokemon.rarity);
  DOM.newPokemonType1.classList.remove('hidden');
  DOM.newPokemonType1.src = `assets/img/poketypes/${pokemon.types[0]}.png`;
  if (pokemon.types.length > 1) {
    DOM.newPokemonType2.classList.remove('hidden');
    DOM.newPokemonType2.src = `assets/img/poketypes/${pokemon.types[1]}.png`;
  } else {
    DOM.newPokemonType2.classList.add('hidden');
  }
}

function rarityLabel(value) {
  if (value === 1) return 'Common';
  if (value === 2) return 'Rare';
  return 'Very Rare';
}

function renderPokedex() {
  if (!game) return;
  const perPage = 9;
  const list = viewState.ownedOnly ? game.pokedex.filter((p) => p.owned > 0) : game.pokedex.slice();
  const totalPages = Math.max(1, Math.ceil(list.length / perPage));
  if (viewState.page > totalPages) viewState.page = totalPages;
  if (viewState.page < 1) viewState.page = 1;

  DOM.pokedexEntries.innerHTML = '';
  const startIndex = (viewState.page - 1) * perPage;
  const pageItems = list.slice(startIndex, startIndex + perPage);

  for (let i = 0; i < perPage; i += 1) {
    const entry = pageItems[i];
    const entryEl = document.createElement('div');
    entryEl.className = 'dex-entry';
    if (!entry) {
      entryEl.classList.add('empty');
      DOM.pokedexEntries.appendChild(entryEl);
      continue;
    }

    const frame = document.createElement('img');
    frame.className = 'dex-frame';
    frame.src = `assets/img/pokedex/${entry.owned > 0 ? 'Green.png' : 'Red.png'}`;
    frame.alt = 'Pokédex entry';

    const pokemonImg = document.createElement('img');
    pokemonImg.className = 'dex-pokemon';
    pokemonImg.src = `assets/img/pokemons/${formatPokemonNumber(entry.idx)}.png`;
    pokemonImg.alt = entry.name;

    const countLabel = document.createElement('span');
    countLabel.className = 'dex-count-label';
    countLabel.textContent = entry.owned > 0 ? 'x' : '';

    const count = document.createElement('span');
    count.className = 'dex-count';
    count.textContent = entry.owned > 0 ? entry.owned : '';

    const name = document.createElement('span');
    name.className = 'dex-name';
    name.textContent = `#${formatPokemonNumber(entry.idx)} ${entry.name}`;

    entryEl.appendChild(frame);
    entryEl.appendChild(pokemonImg);
    entryEl.appendChild(countLabel);
    entryEl.appendChild(count);
    entryEl.appendChild(name);

    if (entry.idx === game.lastPokemonWonId) {
      entryEl.classList.add('highlight');
    }

    DOM.pokedexEntries.appendChild(entryEl);
  }
}

function changePokedexPage(direction) {
  if (!game) return;
  const perPage = 9;
  const listLength = viewState.ownedOnly
    ? game.pokedex.filter((p) => p.owned > 0).length
    : game.pokedex.length;
  const totalPages = Math.max(1, Math.ceil(listLength / perPage));
  viewState.page += direction;
  if (viewState.page < 1) viewState.page = totalPages;
  if (viewState.page > totalPages) viewState.page = 1;
  renderPokedex();
}

function formatPokemonNumber(idx) {
  return idx.toString().padStart(3, '0');
}

function init() {
  cacheDom();
  bindEvents();
  loadPokedex()
    .then(() => {
      loadGame();
      if (!game) {
        showScreen('new-user');
        return;
      }
      if (game.activeTimer && !game.activeTimer.complete) {
        startTimerInterval();
        showScreen('timer');
      } else {
        showScreen('start');
      }
    })
    .catch((error) => {
      console.error('Failed to load pokedex', error);
      showScreen('new-user');
    });
}

document.addEventListener('DOMContentLoaded', init);

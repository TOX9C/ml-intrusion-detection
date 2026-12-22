// Buttons that switch panes: <div class="pick" data-for="id"> + <div id="id"><div class="pane">…
for (const pick of document.querySelectorAll('.pick[data-for]')) {
  const panes = [...document.getElementById(pick.dataset.for).children];
  const buttons = [...pick.querySelectorAll('button')];
  const show = i => {
    panes.forEach((p, n) => { p.hidden = n !== i; });
    buttons.forEach((b, n) => b.setAttribute('aria-pressed', n === i));
  };
  buttons.forEach((b, i) => b.addEventListener('click', () => show(i)));
  show(0);
}

// Lesson 2: guess whether a flow is normal or an attack
for (const guess of document.querySelectorAll('[data-guess]')) {
  const result = guess.querySelector('.result');
  for (const b of guess.querySelectorAll('button')) {
    b.addEventListener('click', () => {
      guess.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
      result.textContent = (b.dataset.say === guess.dataset.guess ? 'Right. ' : 'Not this time. ') + result.dataset.why;
    });
  }
}

// Lesson 6: how jumpy should the alarm be?
const slider = document.getElementById('jumpy');
if (slider) {
  // 20 burglars and 80 cats; a jumpier alarm catches more of both. Made-up numbers.
  const steps = [[4, 0], [9, 1], [14, 4], [17, 12], [19, 30], [20, 62]];
  const set = (id, text) => { document.getElementById(id).textContent = text; };
  const draw = () => {
    const [hit, wrong] = steps[slider.value];
    const recall = hit / 20, precision = hit / (hit + wrong);
    const f1 = 2 * precision * recall / (precision + recall);
    set('caught', `${hit} of 20 burglars`);
    set('false', `${wrong} of 80 cats`);
    for (const [id, v] of [['recall', recall], ['precision', precision], ['f1', f1]]) {
      set(`${id}-v`, v.toFixed(2));
      document.getElementById(`${id}-b`).style.width = `${v * 100}%`;
    }
  };
  slider.addEventListener('input', draw);
  draw();
}

// Glossary search
const search = document.querySelector('input[type="search"]');
if (search) {
  const rows = [...document.querySelectorAll('tbody tr')];
  search.addEventListener('input', () => {
    const q = search.value.trim().toLowerCase();
    rows.forEach(r => { r.hidden = !r.textContent.toLowerCase().includes(q); });
  });
}

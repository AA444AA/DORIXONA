const $ = (id) => document.getElementById(id);

function clean(value) {
  const span = document.createElement('span');
  span.textContent = value ?? '';
  return span.innerHTML;
}

function notify(text) {
  const toast = $('toast');
  toast.textContent = text;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 2800);
}

function stars(score) {
  return score ? `<span class="stars">${'★'.repeat(Math.round(score))}${'☆'.repeat(5 - Math.round(score))}</span>` : '<span class="gray">нет оценок</span>';
}

function showDialog(html) {
  $('dialog-body').innerHTML = html;
  $('dialog').showModal();
}

function localDate(offset = 0) {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  return d.toLocaleDateString('sv-SE');
}

const loaders = {
  home: loadBoard,
  physicians: loadPhysicians,
  events: () => loadNotices('event', 'events'),
  sales: () => loadNotices('sale', 'sales'),
  gallery: loadGallery,
  account: loadAccount,
  manage: () => loadManage('patients'),
  auth: () => {},
};

function showView(view) {
  const user = storage.user;
  if (view === 'account' && !user) view = 'auth';
  if (view === 'manage' && !(user && user.is_staff)) view = 'home';
  if (view === 'auth' && user) view = 'account';

  document.querySelectorAll('.view').forEach((el) => el.classList.toggle('active', el.id === 'view-' + view));
  document.querySelectorAll('#menu a').forEach((a) => a.classList.toggle('active', a.dataset.view === view));
  loaders[view]().catch((err) => notify(err.message));
}

function refreshMenu() {
  const user = storage.user;
  document.querySelectorAll('#menu a[data-need]').forEach((a) => {
    const need = a.dataset.need;
    const visible = (need === 'guest' && !user) || (need === 'user' && user) || (need === 'staff' && user && user.is_staff);
    a.style.display = visible ? '' : 'none';
  });
  $('who').innerHTML = user
    ? `${clean(user.first_name)} ${clean(user.last_name)}<br>${user.is_superuser ? 'директор' : user.is_staff ? 'модератор' : 'пациент'}<br><button id="logout">Выйти</button>`
    : 'Гость';
  if (user) {
    $('logout').onclick = () => {
      storage.clear();
      refreshMenu();
      showView('home');
    };
  }
}

async function loadBoard() {
  const data = await api('notices/?type=board');
  $('board').innerHTML = data.results.map((n) => `
    <div class="note">
      <b>${clean(n.title)}</b>
      <div>${clean(n.body)}</div>
      <span class="gray">${new Date(n.created_at).toLocaleDateString('ru-RU')}</span>
    </div>`).join('') || '<p class="gray">Объявлений пока нет</p>';
}

async function loadNotices(type, target) {
  const data = await api('notices/?type=' + type);
  $(target).innerHTML = data.results.map((n) => `
    <div class="tile">
      ${n.picture ? `<img src="${n.picture}" alt="">` : ''}
      <div class="inner">
        <h3>${clean(n.title)}</h3>
        <p>${clean(n.body)}</p>
        <span class="gray">${n.starts ? 'с ' + n.starts : ''} ${n.ends ? 'по ' + n.ends : ''}</span>
      </div>
    </div>`).join('') || '<p class="gray">Пока ничего нет</p>';
}

async function loadGallery() {
  const data = await api('gallery/?limit=50');
  $('gallery').innerHTML = data.results.map((p) => `
    <figure><img src="${p.file}" alt=""><figcaption>${clean(p.caption)}</figcaption></figure>`).join('');
}

let physiciansCache = [];

async function loadPhysicians() {
  physiciansCache = await api('physicians/');
  const filter = $('speciality-filter');
  const chosen = filter.value;
  const specialities = [...new Set(physiciansCache.map((p) => p.speciality))];
  filter.innerHTML = '<option value="">Все специальности</option>' +
    specialities.map((s) => `<option ${s === chosen ? 'selected' : ''}>${clean(s)}</option>`).join('');
  drawPhysicians();
}

function drawPhysicians() {
  const chosen = $('speciality-filter').value;
  $('physicians').innerHTML = physiciansCache
    .filter((p) => !chosen || p.speciality === chosen)
    .map((p) => `
      <div class="tile">
        ${p.photo ? `<img src="${p.photo}" alt="">` : ''}
        <div class="inner">
          <h3>${clean(p.last_name)} ${clean(p.first_name)}</h3>
          <div>${clean(p.speciality)} · каб. ${p.room}</div>
          <div class="gray">${clean(p.category_name)}</div>
          <p>${stars(p.average_score)} ${p.average_score || ''}</p>
          <button class="btn btn-small" data-book="${p.id}">Записаться</button>
        </div>
      </div>`).join('');
}

$('speciality-filter').onchange = drawPhysicians;

$('physicians').onclick = (e) => {
  const id = e.target.dataset.book;
  if (!id) return;
  if (!storage.user) {
    notify('Сначала войдите в аккаунт');
    showView('auth');
    return;
  }
  showView('account');
  setTimeout(() => {
    $('visit-physician').value = id;
    loadHours();
  }, 300);
};

$('login-form').onsubmit = async (e) => {
  e.preventDefault();
  try {
    storage.save(await api('auth/login/', 'POST', {
      username: e.target.username.value,
      password: e.target.password.value,
    }));
    storage.setUser(await api('me/'));
    refreshMenu();
    notify('Добро пожаловать!');
    showView(storage.user.is_staff ? 'manage' : 'account');
  } catch {
    notify('Неверный логин или пароль');
  }
};

$('signup-form').onsubmit = async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  try {
    await api('auth/signup/', 'POST', data);
    storage.save(await api('auth/login/', 'POST', { username: data.username, password: data.password }));
    storage.setUser(await api('me/'));
    refreshMenu();
    notify('Аккаунт создан');
    showView('account');
  } catch (err) {
    notify(err.message);
  }
};

let visitsWhen = 'future';
let pickedHour = null;

async function loadAccount() {
  const me = await api('me/');
  storage.setUser(me);
  const form = $('profile-form');
  ['first_name', 'last_name', 'email'].forEach((f) => { form[f].value = me[f] || ''; });
  ['phone', 'birthday', 'address'].forEach((f) => { form[f].value = (me.profile && me.profile[f]) || ''; });

  if (!physiciansCache.length) physiciansCache = await api('physicians/');
  const select = $('visit-physician');
  const current = select.value;
  select.innerHTML = physiciansCache.map((p) =>
    `<option value="${p.id}">${clean(p.last_name)} ${clean(p.first_name)} — ${clean(p.speciality)}</option>`).join('');
  if (current) select.value = current;

  const day = $('visit-day');
  day.min = localDate();
  if (!day.value) day.value = localDate(1);
  await loadHours();
  await loadVisits();
}

async function loadHours() {
  pickedHour = null;
  const hours = await api(`physicians/${$('visit-physician').value}/free-hours/?day=${$('visit-day').value}`);
  $('visit-hours').innerHTML = hours.length
    ? hours.map((h) => `<span data-hour="${h}">${h}</span>`).join('')
    : '<span class="gray">Нет свободного времени (выходной или всё занято)</span>';
}

$('visit-physician').onchange = loadHours;
$('visit-day').onchange = loadHours;

$('visit-hours').onclick = (e) => {
  const hour = e.target.dataset.hour;
  if (!hour) return;
  pickedHour = hour;
  document.querySelectorAll('#visit-hours span').forEach((s) => s.classList.toggle('picked', s.dataset.hour === hour));
};

$('visit-form').onsubmit = async (e) => {
  e.preventDefault();
  if (!pickedHour) {
    notify('Выберите время');
    return;
  }
  try {
    await api('visits/', 'POST', {
      physician: Number($('visit-physician').value),
      day: $('visit-day').value,
      hour: pickedHour,
      complaint: e.target.complaint.value,
    });
    e.target.complaint.value = '';
    notify('Вы записаны!');
    await loadHours();
    visitsWhen = 'future';
    await loadVisits();
  } catch (err) {
    notify(err.message);
  }
};

$('profile-form').onsubmit = async (e) => {
  e.preventDefault();
  const f = e.target;
  try {
    const me = await api('me/', 'PATCH', {
      first_name: f.first_name.value,
      last_name: f.last_name.value,
      email: f.email.value,
      profile: { phone: f.phone.value, birthday: f.birthday.value || null, address: f.address.value },
    });
    storage.setUser(me);
    refreshMenu();
    notify('Данные сохранены');
  } catch (err) {
    notify(err.message);
  }
};

document.querySelectorAll('[data-when]').forEach((btn) => {
  btn.onclick = () => {
    visitsWhen = btn.dataset.when;
    loadVisits();
  };
});

function visitCard(v) {
  let actions = '';
  if (!v.is_finished) {
    actions = `<button class="btn btn-small btn-danger" data-cancel="${v.id}">Отменить</button>`;
  } else if (v.review) {
    actions = `${stars(v.review.score)}`;
  } else {
    actions = `<button class="btn btn-small" data-review="${v.id}">Оценить</button>`;
  }
  return `
    <div class="visit">
      <div>
        <b>${v.day}, ${v.hour}</b> — ${clean(v.physician_name)}<br>
        <span class="gray">${clean(v.complaint)}</span>
        ${v.review && v.review.text ? `<br><i class="gray">«${clean(v.review.text)}»</i>` : ''}
      </div>
      <div>${actions}</div>
    </div>`;
}

async function loadVisits(offset = 0) {
  document.querySelectorAll('[data-when]').forEach((b) => b.classList.toggle('active', b.dataset.when === visitsWhen));
  const data = await api(`visits/?when=${visitsWhen}&offset=${offset}`);
  const html = data.results.map(visitCard).join('');
  if (offset === 0) {
    $('visits').innerHTML = html || '<p class="gray">Записей нет</p>';
  } else {
    $('visits').insertAdjacentHTML('beforeend', html);
  }
  const nextOffset = offset + data.results.length;
  $('visits-more').innerHTML = data.next
    ? `<button class="btn btn-light" onclick="loadVisits(${nextOffset})">Показать ещё</button>`
    : '';
}

$('visits').onclick = async (e) => {
  const cancelId = e.target.dataset.cancel;
  const reviewId = e.target.dataset.review;
  if (cancelId && confirm('Отменить запись на приём?')) {
    try {
      await api(`visits/${cancelId}/`, 'DELETE');
      notify('Запись отменена');
      loadVisits();
      loadHours();
    } catch (err) {
      notify(err.message);
    }
  }
  if (reviewId) {
    showDialog(`
      <h3>Оценка приёма</h3>
      <form id="review-form">
        <label>Оценка
          <select name="score">
            <option value="5">5 — отлично</option>
            <option value="4">4 — хорошо</option>
            <option value="3">3 — нормально</option>
            <option value="2">2 — плохо</option>
            <option value="1">1 — очень плохо</option>
          </select>
        </label>
        <label>Отзыв<textarea name="text" rows="3"></textarea></label>
        <button class="btn">Отправить</button>
      </form>`);
    $('review-form').onsubmit = async (ev) => {
      ev.preventDefault();
      try {
        await api(`visits/${reviewId}/review/`, 'POST', {
          score: Number(ev.target.score.value),
          text: ev.target.text.value,
        });
        $('dialog').close();
        notify('Спасибо за отзыв!');
        loadVisits();
      } catch (err) {
        notify(err.message);
      }
    };
  }
};

function visitsTable(list, withDelete = false) {
  if (!list.length) return '<p class="gray">Записей нет</p>';
  return `<table>
    <tr><th>Дата</th><th>Пациент</th><th>Врач</th><th>Причина</th><th>Оценка</th>${withDelete ? '<th></th>' : ''}</tr>
    ${list.map((v) => `<tr>
      <td>${v.day} ${v.hour}</td>
      <td>${clean(v.patient_name)}</td>
      <td>${clean(v.physician_name)}</td>
      <td>${clean(v.complaint)}</td>
      <td>${v.review ? stars(v.review.score) : '—'}</td>
      ${withDelete ? `<td><button class="btn btn-small btn-danger" data-remove="${v.id}">Удалить</button></td>` : ''}
    </tr>`).join('')}
  </table>`;
}

async function loadManage(tab, offset = 0) {
  document.querySelectorAll('[data-tab]').forEach((b) => b.classList.toggle('active', b.dataset.tab === tab));
  const box = $('manage');

  if (tab === 'patients') {
    const data = await api('patients/?limit=100');
    box.innerHTML = `<table>
      <tr><th>Пациент</th><th>Телефон</th><th>Email</th><th></th></tr>
      ${data.results.map((p) => `<tr>
        <td>${clean(p.last_name)} ${clean(p.first_name)}</td>
        <td>${clean(p.profile && p.profile.phone)}</td>
        <td>${clean(p.email)}</td>
        <td><button class="btn btn-small btn-light" data-history="patients/${p.id}/visits/?limit=100">История</button></td>
      </tr>`).join('')}
    </table>`;
  }

  if (tab === 'physicians') {
    const list = await api('physicians/');
    box.innerHTML = `<table>
      <tr><th>Врач</th><th>Специальность</th><th>Кабинет</th><th>Рейтинг</th><th></th></tr>
      ${list.map((p) => `<tr>
        <td>${clean(p.last_name)} ${clean(p.first_name)}</td>
        <td>${clean(p.speciality)}</td>
        <td>${p.room}</td>
        <td>${stars(p.average_score)}</td>
        <td><button class="btn btn-small btn-light" data-history="physicians/${p.id}/visits/">Приёмы</button></td>
      </tr>`).join('')}
    </table>`;
  }

  if (tab === 'visits') {
    const data = await api(`visits/?offset=${offset}`);
    box.innerHTML = visitsTable(data.results, true) + `<div class="more">
      ${data.previous !== null ? `<button class="btn btn-light btn-small" onclick="loadManage('visits', ${Math.max(offset - 8, 0)})">← Назад</button>` : ''}
      ${data.next ? `<button class="btn btn-light btn-small" onclick="loadManage('visits', ${offset + 8})">Вперёд →</button>` : ''}
    </div>`;
  }

  if (tab === 'reviews') {
    const data = await api('reviews/?limit=100');
    box.innerHTML = `<table>
      <tr><th>Дата приёма</th><th>Врач</th><th>Пациент</th><th>Оценка</th><th>Отзыв</th></tr>
      ${data.results.map((r) => `<tr>
        <td>${r.day}</td><td>${clean(r.physician)}</td><td>${clean(r.patient)}</td>
        <td>${stars(r.score)}</td><td>${clean(r.text) || '—'}</td>
      </tr>`).join('')}
    </table>`;
  }
}

$('manage-tabs').onclick = (e) => {
  if (e.target.dataset.tab) loadManage(e.target.dataset.tab).catch((err) => notify(err.message));
};

$('manage').onclick = async (e) => {
  const history = e.target.dataset.history;
  const removeId = e.target.dataset.remove;
  if (history) {
    const data = await api(history);
    showDialog(`<h3>История приёмов</h3>${visitsTable(data.results || data)}`);
  }
  if (removeId && confirm('Удалить запись пациента?')) {
    try {
      await api(`visits/${removeId}/`, 'DELETE');
      notify('Запись удалена');
      loadManage('visits');
    } catch {
      notify('Удалять чужие записи может только директор');
    }
  }
};

$('menu').onclick = (e) => {
  if (e.target.dataset.view) showView(e.target.dataset.view);
};

document.querySelectorAll('[data-go]').forEach((btn) => {
  btn.onclick = () => showView(btn.dataset.go);
});

refreshMenu();
showView('home');

const SERVER = 'http://127.0.0.1:8000/api/';

const storage = {
  get access() { return sessionStorage.getItem('access'); },
  get refresh() { return sessionStorage.getItem('refresh'); },
  get user() { return JSON.parse(sessionStorage.getItem('user') || 'null'); },
  save(tokens) {
    if (tokens.access) sessionStorage.setItem('access', tokens.access);
    if (tokens.refresh) sessionStorage.setItem('refresh', tokens.refresh);
  },
  setUser(user) { sessionStorage.setItem('user', JSON.stringify(user)); },
  clear() { sessionStorage.clear(); },
};

function errorText(data) {
  if (!data) return 'Ошибка сервера';
  if (data.detail) return data.detail;
  return Object.values(data).flat().map((v) => (typeof v === 'object' ? errorText(v) : v)).join(' ');
}

async function renewToken() {
  if (!storage.refresh) return false;
  const res = await fetch(SERVER + 'auth/refresh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh: storage.refresh }),
  });
  if (!res.ok) return false;
  storage.save(await res.json());
  return true;
}

async function api(path, method = 'GET', data = null, again = true) {
  const options = { method, headers: { 'Content-Type': 'application/json' } };
  if (storage.access) options.headers.Authorization = 'Bearer ' + storage.access;
  if (data) options.body = JSON.stringify(data);

  let res;
  try {
    res = await fetch(SERVER + path, options);
  } catch {
    throw new Error('Нет связи с сервером');
  }

  if (res.status === 401 && again && storage.refresh) {
    if (await renewToken()) return api(path, method, data, false);
    storage.clear();
  }
  if (res.status === 204) return null;

  const body = await res.json().catch(() => null);
  if (!res.ok) throw new Error(errorText(body));
  return body;
}

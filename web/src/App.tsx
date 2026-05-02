import React, { createContext, useContext, useEffect, useState } from "react";
import { Navigate, NavLink, Route, Routes, useLocation, useSearchParams } from "react-router-dom";
import {
  apiRequest,
  clearTokens,
  getAccessToken,
  getMe,
  login,
  logout,
  buildAssetQuery,
  publicRequest,
} from "./api";
import type { Asset, AssetFile, Me, Role, WeatherData } from "./api";
import { applySeo } from "./seo";

type AuthContextType = {
  me: Me | null;
  loading: boolean;
  signIn: (username: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  reloadMe: () => Promise<void>;
};

const AuthCtx = createContext<AuthContextType>({
  me: null,
  loading: true,
  signIn: async () => {},
  signOut: async () => {},
  reloadMe: async () => {},
});

function useAuth() {
  return useContext(AuthCtx);
}

function ProtectedRoute({ roles, children }: { roles: Role[]; children: React.ReactNode }) {
  const { me, loading } = useAuth();

  if (loading) return <div className="page">Загрузка...</div>;
  if (!me) return <Navigate to="/login" replace />;
  if (!roles.includes(me.role)) return <Navigate to="/forbidden" replace />;

  return <>{children}</>;
}

function Seo({ title, description, canonicalPath }: { title: string; description: string; canonicalPath: string }) {
  useEffect(() => {
    applySeo({ title, description, canonicalPath });
  }, [title, description, canonicalPath]);

  return null;
}

function Layout({ children }: { children: React.ReactNode }) {
  const { me, signOut } = useAuth();

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    isActive ? "nav-link nav-link-active" : "nav-link";

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark" />
          <b>Asset Similarity</b>
        </div>

        <nav className="nav">
          <NavLink to="/" end className={linkClass}>Поиск</NavLink>
          <NavLink to="/library" className={linkClass}>Каталог</NavLink>
          <NavLink to="/unity" className={linkClass}>Unity</NavLink>
          <NavLink to="/external" className={linkClass}>Погода</NavLink>
          {me?.role === "admin" && <NavLink to="/admin" className={linkClass}>Admin</NavLink>}
        </nav>

        <div className="userbar">
          <span>user: <b>{me?.username || "guest"}</b></span>
          <span>роль: <b className="role">{me?.role || "guest"}</b></span>
          <button onClick={signOut}>Выйти</button>
        </div>
      </header>

      <main className="content">{children}</main>
    </div>
  );
}

function Section({ title, children, right }: { title: string; children: React.ReactNode; right?: React.ReactNode }) {
  return (
    <section className="section">
      <div className="section-head">
        <h2>{title}</h2>
        {right}
      </div>
      {children}
    </section>
  );
}

function LoginPage() {
  const { signIn } = useAuth();
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("1234");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr("");
    setLoading(true);

    try {
      await signIn(username, password);
    } catch (error) {
      setErr(String(error));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <Seo
        title="Asset Similarity — вход"
        description="Вход в систему Asset Similarity."
        canonicalPath="/login"
      />

      <div className="login-card">
        <h1>Вход</h1>
        <p className="muted">Войди в свой аккаунт.</p>

        <form onSubmit={submit} className="form">
          <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Логин" />
          <input value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Пароль" type="password" />
          <button disabled={loading}>{loading ? "Вхожу..." : "Войти"}</button>
        </form>

        {err && <div className="error-text">{err}</div>}

        <div className="quick-login">
          <button type="button" onClick={() => { setUsername("admin"); setPassword("1234"); }}>admin / 1234</button>
          <button type="button" onClick={() => { setUsername("user1"); setPassword("1234"); }}>user1 / 1234</button>
        </div>
      </div>
    </div>
  );
}

function ForbiddenPage() {
  const { me } = useAuth();

  return (
    <Layout>
      <Section title="Доступ запрещён">
        <div className="error-box">
          <h3>Доступ запрещён</h3>
          <p>У твоего аккаунта нет доступа к этой странице.</p>
        </div>
      </Section>
    </Layout>
  );
}

function SearchPage() {
  const { me } = useAuth();
  const [output, setOutput] = useState("");

  async function check() {
    const res = await apiRequest("/assets");
    const text = await res.text();
    setOutput(`${res.status} ${res.statusText}\n\n${text}`);
  }

  return (
    <Layout>
      <Seo
        title="Asset Similarity — поиск ассетов"
        description="Поиск ассетов для игровых проектов."
        canonicalPath="/"
      />

      <Section title="Поиск по изображению">
        <div className="mock-hero" />

        <div className="card">
          <h3>Поиск ассетов</h3>
          <p className="muted">Здесь можно проверить доступ к каталогу ассетов.</p>
          <button onClick={check}>Открыть каталог ассетов</button>
          <pre className="output">{output || "Здесь появится результат."}</pre>
        </div>
      </Section>
    </Layout>
  );
}

function LibraryPage() {
  const { me } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();

  const [items, setItems] = useState<Asset[]>([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(1);
  const [output, setOutput] = useState("");

  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [tag, setTag] = useState(searchParams.get("tag") || "");
  const [owner, setOwner] = useState(searchParams.get("owner") || "");
  const [sortBy, setSortBy] = useState(searchParams.get("sort_by") || "id");
  const [sortDir, setSortDir] = useState(searchParams.get("sort_dir") || "asc");
  const [page, setPage] = useState(Number(searchParams.get("page") || "1"));
  const [pageSize, setPageSize] = useState(Number(searchParams.get("page_size") || "5"));

  const [newName, setNewName] = useState("");
  const [newTags, setNewTags] = useState("");
  const [newDescription, setNewDescription] = useState("");

  const [selectedAssetId, setSelectedAssetId] = useState<number | null>(null);
  const [files, setFiles] = useState<AssetFile[]>([]);
  const [file, setFile] = useState<File | null>(null);

  const presets = [
    { title: "Все", tag: "" },
    { title: "Текстуры", tag: "texture" },
    { title: "Улица", tag: "street" },
    { title: "Дерево", tag: "wood" },
    { title: "Металл", tag: "metal" },
    { title: "Природа", tag: "nature" },
  ];

  function getPreviewClass(asset: Asset) {
    const text = `${asset.name} ${asset.tags}`.toLowerCase();

    if (text.includes("wood")) return "preview-wood";
    if (text.includes("metal") || text.includes("rust")) return "preview-metal";
    if (text.includes("street") || text.includes("asphalt")) return "preview-street";
    if (text.includes("brick") || text.includes("wall")) return "preview-brick";
    if (text.includes("nature") || text.includes("moss") || text.includes("forest")) return "preview-nature";

    return "preview-default";
  }

  async function loadAssets(nextPage = page) {
    const query = buildAssetQuery({
      search,
      tag,
      owner,
      sort_by: sortBy,
      sort_dir: sortDir,
      page: nextPage,
      page_size: pageSize,
    });

    setSearchParams(query);
    setOutput("Загрузка...");

    const res = await apiRequest(`/assets?${query}`);
    const text = await res.text();

    if (!res.ok) {
      setOutput(`${res.status} ${res.statusText}\n\n${text}`);
      return;
    }

    const data = JSON.parse(text);

    setItems(data.items || []);
    setTotal(data.total || 0);
    setPages(data.pages || 1);
    setPage(data.page || nextPage);

    setOutput(`Найдено ассетов: ${data.total}`);
  }

  async function createAsset() {
    if (!newName.trim()) {
      setOutput("Введите название ассета");
      return;
    }

    const res = await apiRequest("/assets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: newName,
        tags: newTags,
        description: newDescription,
      }),
    });

    const text = await res.text();
    setOutput(`${res.status} ${res.statusText}\n\n${text}`);

    if (res.ok) {
      setNewName("");
      setNewTags("");
      setNewDescription("");
      await loadAssets(1);
    }
  }

  async function updateAsset(asset: Asset) {
    const newValue = prompt("Новое название:", asset.name);
    if (!newValue) return;

    const res = await apiRequest(`/assets/${asset.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: newValue,
        tags: asset.tags,
        description: asset.description,
      }),
    });

    const text = await res.text();
    setOutput(`${res.status} ${res.statusText}\n\n${text}`);

    if (res.ok) await loadAssets(page);
  }

  async function deleteAsset(id: number) {
    const res = await apiRequest(`/assets/${id}`, { method: "DELETE" });
    const text = await res.text();

    setOutput(`${res.status} ${res.statusText}\n\n${text}`);

    if (res.ok) await loadAssets(page);
  }

  async function loadFiles(assetId: number) {
    setSelectedAssetId(assetId);
    setFiles([]);

    const res = await apiRequest(`/assets/${assetId}/files`);
    const text = await res.text();

    if (!res.ok) {
      setOutput(`${res.status} ${res.statusText}\n\n${text}`);
      return;
    }

    const data = JSON.parse(text);
    setFiles(data.items || []);
  }

  async function uploadFile() {
    if (!selectedAssetId) {
      setOutput("Сначала выбери ассет");
      return;
    }

    if (!file) {
      setOutput("Выбери файл");
      return;
    }

    const fd = new FormData();
    fd.append("file", file);

    const res = await apiRequest(`/assets/${selectedAssetId}/files`, {
      method: "POST",
      body: fd,
    });

    const text = await res.text();
    setOutput(`${res.status} ${res.statusText}\n\n${text}`);

    if (res.ok) {
      setFile(null);
      await loadFiles(selectedAssetId);
    }
  }

  async function deleteFile(fileId: number) {
    const res = await apiRequest(`/files/${fileId}`, { method: "DELETE" });
    const text = await res.text();

    setOutput(`${res.status} ${res.statusText}\n\n${text}`);

    if (selectedAssetId && res.ok) await loadFiles(selectedAssetId);
  }

  async function downloadFile(fileId: number, originalName: string) {
    const res = await apiRequest(`/files/${fileId}/download`);

    if (!res.ok) {
      const text = await res.text();
      setOutput(`${res.status} ${res.statusText}\n\n${text}`);
      return;
    }

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = originalName;
    document.body.appendChild(a);
    a.click();

    a.remove();
    window.URL.revokeObjectURL(url);

    setOutput(`Файл скачан: ${originalName}`);
  }

  async function choosePreset(nextTag: string) {
    setTag(nextTag);
    setPage(1);

    const query = buildAssetQuery({
      search,
      tag: nextTag,
      owner,
      sort_by: sortBy,
      sort_dir: sortDir,
      page: 1,
      page_size: pageSize,
    });

    setSearchParams(query);
    setOutput("Загрузка...");

    const res = await apiRequest(`/assets?${query}`);
    const text = await res.text();

    if (!res.ok) {
      setOutput(`${res.status} ${res.statusText}\n\n${text}`);
      return;
    }

    const data = JSON.parse(text);
    setItems(data.items || []);
    setTotal(data.total || 0);
    setPages(data.pages || 1);
    setPage(data.page || 1);
    setOutput(`Найдено ассетов: ${data.total}`);
  }

  function resetFilters() {
    setSearch("");
    setTag("");
    setOwner("");
    setSortBy("id");
    setSortDir("asc");
    setPage(1);
    setPageSize(5);
  }

  useEffect(() => {
    loadAssets(page);
  }, []);

  return (
    <Layout>
      <Seo
        title="Asset Similarity — каталог ассетов"
        description="Каталог ассетов с поиском, фильтрами, сортировкой и файлами."
        canonicalPath="/library"
      />

      <Section title="Каталог ассетов" right={<span className="badge">роль: {me?.role}</span>}>
        <div className="asset-toolbar card">
          <div>
            <h3>Библиотека проекта</h3>
            <p className="muted">Поиск, фильтры, сортировка, файлы и управление ассетами.</p>
          </div>

          <div className="asset-stats">
            <span>{total}</span>
            <small>ассетов найдено</small>
          </div>
        </div>

        <div className="preset-tabs">
          {presets.map((p) => (
            <button
              key={p.title}
              className={tag === p.tag ? "preset-tab active-preset" : "preset-tab"}
              onClick={() => choosePreset(p.tag)}
            >
              {p.title}
            </button>
          ))}
        </div>

        <div className="dashboard-grid">
          <div className="card panel-main">
            <div className="list-head">
              <h3>Фильтры и сортировка</h3>
              <button onClick={resetFilters}>Сбросить</button>
            </div>

            <div className="filter-grid">
              <label>
                <span>Поиск</span>
                <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="wood, metal, street..." />
              </label>

              <label>
                <span>Владелец</span>
                <select value={owner} onChange={(e) => setOwner(e.target.value)}>
                  <option value="">Все владельцы</option>
                  <option value="admin">admin</option>
                  <option value="user1">user1</option>
                </select>
              </label>

              <label>
                <span>На странице</span>
                <select value={pageSize} onChange={(e) => setPageSize(Number(e.target.value))}>
                  <option value={2}>2</option>
                  <option value={5}>5</option>
                  <option value={10}>10</option>
                </select>
              </label>
            </div>

            <div className="sort-tabs">
              <button className={sortBy === "id" ? "sort-tab active-sort" : "sort-tab"} onClick={() => setSortBy("id")}>ID</button>
              <button className={sortBy === "name" ? "sort-tab active-sort" : "sort-tab"} onClick={() => setSortBy("name")}>Название</button>
              <button className={sortBy === "owner" ? "sort-tab active-sort" : "sort-tab"} onClick={() => setSortBy("owner")}>Владелец</button>
              <button className={sortBy === "tags" ? "sort-tab active-sort" : "sort-tab"} onClick={() => setSortBy("tags")}>Теги</button>
              <button className="sort-tab" onClick={() => setSortDir(sortDir === "asc" ? "desc" : "asc")}>
                {sortDir === "asc" ? "↑ По возрастанию" : "↓ По убыванию"}
              </button>
            </div>

            <div className="actions">
              <button onClick={() => loadAssets(1)}>Применить фильтры</button>
            </div>
          </div>

          <div className="card panel-side">
            <h3>Новый ассет</h3>

            <div className="form">
              <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="Название ассета" />
              <input value={newTags} onChange={(e) => setNewTags(e.target.value)} placeholder="Теги: wood, texture..." />
              <input value={newDescription} onChange={(e) => setNewDescription(e.target.value)} placeholder="Описание" />
              <button onClick={createAsset}>Добавить в каталог</button>
            </div>
          </div>
        </div>

        <div className="asset-gallery">
          {items.map((asset) => (
            <div className="asset-card" key={asset.id}>
              <div className={`asset-preview ${getPreviewClass(asset)}`}>
                <span>{asset.name.slice(0, 2).toUpperCase()}</span>
              </div>

              <div className="asset-card-body">
                <div className="asset-card-title">
                  <b>{asset.name}</b>
                  <small>#{asset.id}</small>
                </div>

                <p>{asset.description || "Описание не указано"}</p>

                <div className="tag-line">
                  <em>{asset.owner}</em>
                  {(asset.tags || "").split(",").filter(Boolean).map((t) => (
                    <i key={t}>{t.trim()}</i>
                  ))}
                </div>
              </div>

              <div className="asset-card-actions">
                <button onClick={() => updateAsset(asset)}>Изменить</button>
                <button onClick={() => loadFiles(asset.id)}>Файлы</button>
                <button className="danger" onClick={() => deleteAsset(asset.id)}>Удалить</button>
              </div>
            </div>
          ))}
        </div>

        <div className="actions pagination">
          <button disabled={page <= 1} onClick={() => loadAssets(page - 1)}>Назад</button>
          <span>Страница {page} / {pages}</span>
          <button disabled={page >= pages} onClick={() => loadAssets(page + 1)}>Вперёд</button>
        </div>

        {selectedAssetId && (
          <div className="card upload-panel">
            <div className="list-head">
              <div>
                <h3>Файлы ассета #{selectedAssetId}</h3>
                <p className="muted">Загрузи изображение, текстуру или описание ассета.</p>
              </div>
              <span className="badge">Файлов: {files.length}</span>
            </div>

            <div className="upload-box">
              <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
              <button onClick={uploadFile}>Загрузить</button>
            </div>

            <div className="file-list">
              {files.length === 0 && <div className="empty-box">Файлов пока нет</div>}

              {files.map((f) => (
                <div className="file-card" key={f.id}>
                  <div className="file-icon">FILE</div>

                  <div className="asset-info">
                    <b>{f.original_name}</b>
                    <span>{f.content_type} · {f.size} байт</span>
                  </div>

                  <div className="row-actions">
                    <button onClick={() => downloadFile(f.id, f.original_name)}>Скачать</button>
                    <button className="danger" onClick={() => deleteFile(f.id)}>Удалить</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        <pre className="output large">{output || "Готово к работе."}</pre>
      </Section>
    </Layout>
  );
}

function UnityPage() {
  const [output, setOutput] = useState("");

  async function ping() {
    const res = await apiRequest("/assets");
    const text = await res.text();
    setOutput(`${res.status} ${res.statusText}\n\n${text}`);
  }

  return (
    <Layout>
      <Seo
        title="Asset Similarity — Unity"
        description="Передача данных каталога в Unity."
        canonicalPath="/unity"
      />

      <Section title="Unity">
        <div className="card">
          <h3>Подключение к Unity</h3>
          <p className="muted">Проверь получение данных каталога для Unity-клиента.</p>
          <button onClick={ping}>Проверить доступ</button>
          <pre className="output">{output || "Здесь появится результат."}</pre>
        </div>
      </Section>
    </Layout>
  );
}

function ExternalPage() {
  const cities = [
    { name: "Москва", lat: "55.7558", lon: "37.6173" },
    { name: "Санкт-Петербург", lat: "59.9311", lon: "30.3609" },
    { name: "Казань", lat: "55.7961", lon: "49.1064" },
    { name: "Новосибирск", lat: "55.0084", lon: "82.9357" },
    { name: "Сочи", lat: "43.5855", lon: "39.7231" },
    { name: "Берлин", lat: "52.5200", lon: "13.4050" },
  ];

  const [city, setCity] = useState(cities[0]);
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [output, setOutput] = useState("");
  const [loading, setLoading] = useState(false);

  async function loadWeather(selected = city) {
    setLoading(true);
    setWeather(null);
    setOutput("");

    try {
      const res = await publicRequest(`/external/weather?latitude=${selected.lat}&longitude=${selected.lon}`);
      const text = await res.text();

      if (!res.ok) {
        setOutput(`${res.status} ${res.statusText}\n\n${text}`);
        return;
      }

      const data = JSON.parse(text);
      setWeather(data);
      setOutput(`Погода обновлена: ${selected.name}`);
    } catch (e) {
      setOutput("Не удалось получить данные: " + String(e));
    } finally {
      setLoading(false);
    }
  }

  function chooseCity(index: number) {
    const selected = cities[index];
    setCity(selected);
    loadWeather(selected);
  }

  return (
    <Layout>
      <Seo
        title="Asset Similarity — погода"
        description="Интеграция стороннего API погоды Погода по городам через FastAPI backend."
        canonicalPath="/external"
      />

      <Section title="Погода">
        <div className="card">
          <div className="list-head">
            <div>
              <h3>Погода по городам</h3>
              <p className="muted">Выбери город, чтобы посмотреть текущую погоду.</p>
            </div>
            <span className="badge">{city.name}</span>
          </div>

          <div className="city-grid">
            {cities.map((c, index) => (
              <button
                key={c.name}
                className={city.name === c.name ? "city-btn active-city" : "city-btn"}
                onClick={() => chooseCity(index)}
              >
                {c.name}
              </button>
            ))}
          </div>

          <button onClick={() => loadWeather()} disabled={loading}>
            {loading ? "Загрузка..." : "Обновить погоду"}
          </button>

          {weather && (
            <div className="weather-grid">
              <div className="weather-card">
                <b>Температура</b>
                <span>{weather.temperature} {weather.units?.temperature_2m}</span>
              </div>

              <div className="weather-card">
                <b>Осадки</b>
                <span>{weather.precipitation} {weather.units?.precipitation}</span>
              </div>

              <div className="weather-card">
                <b>Ветер</b>
                <span>{weather.wind_speed} {weather.units?.wind_speed_10m}</span>
              </div>

              <div className="weather-card">
                <b>Источник</b>
                <span>{weather.source}</span>
              </div>
            </div>
          )}

          <pre className="output">{output || "Выбери город или обнови погоду."}</pre>
        </div>
      </Section>
    </Layout>
  );
}

function AdminPage() {
  const [output, setOutput] = useState("");

  async function makeUserAdmin() {
    const res = await apiRequest("/users/user1/role/admin", { method: "PUT" });
    const text = await res.text();
    setOutput(`${res.status} ${res.statusText}\n\n${text}`);
  }

  return (
    <Layout>
      <Seo
        title="Asset Similarity — администрирование"
        description="Панель управления пользователями."
        canonicalPath="/admin"
      />

      <Section title="Админ-панель">
        <div className="card">
          <h3>Пользователи и роли</h3>
          <p className="muted">Доступно только администратору.</p>
          <button onClick={makeUserAdmin}>Назначить user1 администратором</button>
          <pre className="output">{output || "Здесь появится результат."}</pre>
        </div>
      </Section>
    </Layout>
  );
}

export default function App() {
  const location = useLocation();
  const [me, setMe] = useState<Me | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    function handleMouseMove(e: MouseEvent) {
      const x = (e.clientX / window.innerWidth) * 100;
      const y = (e.clientY / window.innerHeight) * 100;

      document.documentElement.style.setProperty("--mouse-x", `${x}%`);
      document.documentElement.style.setProperty("--mouse-y", `${y}%`);
    }

    window.addEventListener("mousemove", handleMouseMove);

    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
    };
  }, []);

  async function reloadMe() {
    try {
      const data = await getMe();
      setMe(data);
    } catch {
      clearTokens();
      setMe(null);
    }
  }

  async function signIn(username: string, password: string) {
    await login(username, password);
    await reloadMe();
  }

  async function signOut() {
    await logout();
    setMe(null);
  }

  useEffect(() => {
    async function init() {
      if (!getAccessToken()) {
        setMe(null);
        setLoading(false);
        return;
      }

      await reloadMe();
      setLoading(false);
    }

    init();
  }, []);

  return (
    <AuthCtx.Provider value={{ me, loading, signIn, signOut, reloadMe }}>
      <div key={location.pathname} className="route-transition">
        <Routes location={location}>
          <Route path="/login" element={me ? <Navigate to="/" replace /> : <LoginPage />} />

          <Route
            path="/"
            element={
              <ProtectedRoute roles={["user", "admin"]}>
                <SearchPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/library"
            element={
              <ProtectedRoute roles={["user", "admin"]}>
                <LibraryPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/unity"
            element={
              <ProtectedRoute roles={["user", "admin"]}>
                <UnityPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/external"
            element={
              <ProtectedRoute roles={["user", "admin"]}>
                <ExternalPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/admin"
            element={
              <ProtectedRoute roles={["admin"]}>
                <AdminPage />
              </ProtectedRoute>
            }
          />

          <Route path="/forbidden" element={<ForbiddenPage />} />
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </div>
    </AuthCtx.Provider>
  );
}

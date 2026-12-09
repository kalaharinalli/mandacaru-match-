import { useEffect, useState } from "react";
import { api, hasToken, Me, setToken } from "./api";
import Auth from "./pages/Auth";
import Matches from "./pages/Matches";
import Conexoes from "./pages/Conexoes";
import Perfil from "./pages/Perfil";
import Painel from "./pages/Painel";

type View = "matches" | "conexoes" | "perfil" | "painel";
const TABS: [View, string][] = [["matches", "Matches"], ["conexoes", "Conexões"], ["perfil", "Meu perfil"], ["painel", "Painel"]];

export function Logo() {
  return (
    <svg width="34" height="34" viewBox="0 0 40 40" aria-hidden="true">
      <rect width="40" height="40" rx="10" fill="#ffd24a" />
      <path d="M18 34V10a2 2 0 0 1 4 0v24zM22 22h4a2 2 0 0 0 2-2v-6a2 2 0 0 1 4 0v6a6 6 0 0 1-6 6h-4zM18 25h-4a6 6 0 0 1-6-6v-4a2 2 0 0 1 4 0v4a2 2 0 0 0 2 2h4z" fill="#1c4e9d" />
      <circle cx="20" cy="8" r="2.4" fill="#d3242b" />
    </svg>
  );
}

export default function App() {
  const [me, setMe] = useState<Me | null>(null);
  const [view, setView] = useState<View>("matches");
  const [carregando, setCarregando] = useState(hasToken());

  const carregarMe = async () => {
    try {
      const m = await api.me();
      setMe(m);
      if (!m.tem_perfil) setView("perfil");
    } catch {
      setMe(null);
    } finally {
      setCarregando(false);
    }
  };
  useEffect(() => { if (hasToken()) carregarMe(); }, []);

  const sair = () => { setToken(null); setMe(null); setView("matches"); };

  if (carregando) return <p className="wrap center">Carregando…</p>;
  if (!me) return <Auth onLogin={carregarMe} />;

  return (
    <>
      <header className="top">
        <div className="wrap row">
          <div className="brand"><Logo /> Mandacaru Match</div>
          <div className="row gap">
            <span className="who">{me.nome} · {me.role}</span>
            <button className="btn ghost" onClick={sair}>Sair</button>
          </div>
        </div>
      </header>
      <nav className="tabs">
        <div className="wrap tabrow" role="tablist">
          {TABS.map(([v, label]) => (
            <button key={v} role="tab" className="tab" aria-selected={view === v} onClick={() => setView(v)}>{label}</button>
          ))}
        </div>
      </nav>
      <main className="wrap main">
        {view === "matches" && <Matches me={me} irParaPerfil={() => setView("perfil")} />}
        {view === "conexoes" && <Conexoes />}
        {view === "perfil" && <Perfil me={me} onSalvo={() => { carregarMe(); setView("matches"); }} onExcluido={sair} />}
        {view === "painel" && <Painel />}
      </main>
    </>
  );
}

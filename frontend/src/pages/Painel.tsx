import { useEffect, useState } from "react";
import { api } from "../api";

type Dados = Awaited<ReturnType<typeof api.painel>>;

function Barras({ titulo, dados }: { titulo: string; dados: Record<string, number> }) {
  const max = Math.max(1, ...Object.values(dados));
  return (
    <div className="panel">
      <h3>{titulo}</h3>
      {Object.entries(dados).map(([k, v]) => (
        <div key={k} className="bar"><span>{k}</span><span><i style={{ width: `${(v / max) * 100}%` }} /></span><span>{v}</span></div>
      ))}
    </div>
  );
}

export default function Painel() {
  const [d, setD] = useState<Dados | null>(null);
  useEffect(() => { api.painel().then(setD); }, []);
  if (!d) return <p className="muted">Carregando…</p>;
  const total = Object.values(d.conexoes_por_status).reduce((a, b) => a + b, 0);
  return (
    <>
      <div className="head"><h1>Painel do ecossistema</h1></div>
      <div className="kpis">
        <div className="kpi"><b>{d.startups}</b>startups</div>
        <div className="kpi"><b>{d.investidores}</b>investidores-anjo</div>
        <div className="kpi"><b>{d.mentores}</b>mentores</div>
        <div className="kpi"><b>{total}</b>conexões ({d.conexoes_por_status.aceita ?? 0} aceitas)</div>
      </div>
      <Barras titulo="Startups por setor" dados={d.startups_por_setor} />
      <Barras titulo="Conexões por status" dados={d.conexoes_por_status} />
    </>
  );
}

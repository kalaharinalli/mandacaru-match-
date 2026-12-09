import { useEffect, useState } from "react";
import { api, Apoiador, brl, Match, Me, Startup } from "../api";

export default function Matches({ me, irParaPerfil }: { me: Me; irParaPerfil: () => void }) {
  const [itens, setItens] = useState<Match[] | null>(null);
  const [erro, setErro] = useState("");
  const [scoreMin, setScoreMin] = useState(0);
  const [busca, setBusca] = useState("");
  const souStartup = me.role === "startup";

  const carregar = () => api.matches(scoreMin).then(setItens).catch((e) => setErro(e.message));
  useEffect(() => { carregar(); }, [scoreMin]);

  async function solicitar(id: number) {
    const msg = souStartup
      ? "Olá! Achamos que nosso perfil combina com sua tese. Podemos conversar?"
      : "Olá! Gostei da proposta de vocês e gostaria de conhecer mais.";
    try { await api.solicitar(id, msg); carregar(); } catch (e) { setErro((e as Error).message); }
  }

  if (erro) return <div className="empty">{erro}{!me.tem_perfil && <> <button className="btn" onClick={irParaPerfil}>Completar perfil</button></>}</div>;
  if (!itens) return <p className="muted">Calculando compatibilidade…</p>;

  const q = busca.toLowerCase();
  const lista = itens.filter((m) => !q || JSON.stringify(m.perfil).toLowerCase().includes(q));

  return (
    <>
      <div className="head">
        <h1>{souStartup ? "Mentores e investidores para você" : "Startups compatíveis com sua tese"}</h1>
        <div className="filters">
          <label className="small">Score mínimo
            <select value={scoreMin} onChange={(e) => setScoreMin(+e.target.value)}>
              {[0, 40, 60, 80].map((n) => <option key={n} value={n}>{n}+</option>)}
            </select>
          </label>
          <label className="small">Buscar
            <input type="search" placeholder="nome, tag, cidade" value={busca} onChange={(e) => setBusca(e.target.value)} />
          </label>
        </div>
      </div>
      <div className="list">
        {lista.length === 0 && <div className="empty">Nenhum match com esses filtros.</div>}
        {lista.map((m) => <Card key={m.perfil.id} m={m} souStartup={souStartup} onSolicitar={solicitar} />)}
      </div>
    </>
  );
}

function Card({ m, souStartup, onSolicitar }: { m: Match; souStartup: boolean; onSolicitar: (id: number) => void }) {
  const st = m.conexao?.status;
  const a = m.perfil as Apoiador, s = m.perfil as Startup;
  return (
    <article className="card">
      <div className="ring" style={{ ["--p" as string]: m.score }} aria-label={`Compatibilidade ${m.score}%`}><b>{m.score}%</b></div>
      <div>
        <h3>{m.perfil.nome}</h3>
        <div className="small">
          {souStartup ? `${a.tipo === "mentor" ? "Mentor" : "Investidor-anjo"} · ${a.cidade}`
            : `${s.setor} · ${s.estagio} · ${s.cidade} · busca ${brl(s.ticket)}`}
        </div>
        <p className="desc">{souStartup ? a.bio : s.descricao}</p>
        <div className="chips">
          {souStartup
            ? <>{a.setores.map((x) => <span key={x} className="chip">{x}</span>)}{a.estagios.map((x) => <span key={x} className="chip g">{x}</span>)}</>
            : s.tags.map((x) => <span key={x} className="chip">{x}</span>)}
        </div>
        <p className="why"><b>Por que combina:</b> {m.motivos.join(" · ") || "pouca afinidade"}</p>
        {!souStartup && (s.financeiro
          ? <p className="why">MRR {s.financeiro.mrr} · Valuation {s.financeiro.valuation} · Runway {s.financeiro.runway}</p>
          : <p className="lock">Dados financeiros liberados após a startup aceitar a conexão.</p>)}
      </div>
      <div className="act">
        {st ? <span className={`st ${st}`}>{st}</span>
          : <button className="btn" onClick={() => onSolicitar(m.perfil.id)}>Solicitar conexão</button>}
      </div>
    </article>
  );
}

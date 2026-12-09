import { useEffect, useState } from "react";
import { api, Conexao } from "../api";

export default function Conexoes() {
  const [itens, setItens] = useState<Conexao[] | null>(null);
  const [erro, setErro] = useState("");
  const carregar = () => api.conexoes().then(setItens).catch((e) => setErro(e.message));
  useEffect(() => { carregar(); }, []);

  async function responder(id: number, status: "aceita" | "recusada") {
    try { await api.responder(id, status); carregar(); } catch (e) { setErro((e as Error).message); }
  }

  if (erro) return <div className="empty">{erro}</div>;
  if (!itens) return <p className="muted">Carregando…</p>;
  return (
    <>
      <div className="head"><h1>Suas conexões</h1></div>
      <div className="list">
        {itens.length === 0 && <div className="empty">Você ainda não tem conexões. Vá em Matches e solicite a primeira.</div>}
        {itens.map((c) => (
          <article key={c.id} className="card two">
            <div>
              <h3>{c.startup} ↔ {c.apoiador}</h3>
              <div className="small">{c.recebida ? "Recebida" : "Enviada"} em {new Date(c.criado_em).toLocaleDateString("pt-BR")}</div>
              {c.mensagem && <p className="desc">“{c.mensagem}”</p>}
            </div>
            <div className="act row gap">
              {c.status === "pendente" && c.recebida ? (
                <>
                  <button className="btn" onClick={() => responder(c.id, "aceita")}>Aceitar</button>
                  <button className="btn sec" onClick={() => responder(c.id, "recusada")}>Recusar</button>
                </>
              ) : <span className={`st ${c.status}`}>{c.status}</span>}
            </div>
          </article>
        ))}
      </div>
    </>
  );
}

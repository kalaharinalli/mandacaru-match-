import { FormEvent, useEffect, useState } from "react";
import { api, ESTAGIOS, Me, SETORES } from "../api";

type P = Record<string, unknown>;

export default function Perfil({ me, onSalvo, onExcluido }: { me: Me; onSalvo: () => void; onExcluido: () => void }) {
  const [p, setP] = useState<P | null>(null);
  const [msg, setMsg] = useState("");
  const [exportado, setExportado] = useState("");
  const [confirmar, setConfirmar] = useState(false);
  useEffect(() => { api.perfil().then(setP).catch((e) => setMsg(e.message)); }, []);
  const startup = me.role === "startup";

  async function salvar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const tags = String(f.get("tags") || "").split(",").map((t) => t.trim()).filter(Boolean);
    try {
      if (startup) {
        await api.salvarStartup({ nome: f.get("nome"), setor: f.get("setor"), estagio: f.get("estagio"),
          ticket: Number(f.get("ticket")), cidade: f.get("cidade"), descricao: f.get("descricao"), tags,
          mrr: f.get("mrr"), valuation: f.get("valuation"), runway: f.get("runway") });
      } else {
        await api.salvarApoiador({ cidade: f.get("cidade"), setores: f.getAll("setores"), estagios: f.getAll("estagios"),
          ticket_min: Number(f.get("ticket_min") || 0), ticket_max: Number(f.get("ticket_max") || 0), bio: f.get("bio"), tags });
      }
      onSalvo();
    } catch (err) { setMsg((err as Error).message); }
  }

  if (!p) return <p className="muted">{msg || "Carregando…"}</p>;
  const v = (k: string, d: string | number = "") => (p[k] as string | number | undefined) ?? d;
  const lista = (k: string) => (p[k] as string[] | undefined) ?? [];

  return (
    <>
      <div className="head"><h1>{p.vazio ? "Complete seu perfil" : "Meu perfil"}</h1></div>
      <form className="form" onSubmit={salvar}>
        {startup ? (
          <>
            <label>Nome da startup<input name="nome" required defaultValue={v("nome", me.nome)} /></label>
            <div className="grid2">
              <label>Setor<select name="setor" defaultValue={v("setor", SETORES[0])}>{SETORES.map((s) => <option key={s}>{s}</option>)}</select></label>
              <label>Estágio<select name="estagio" defaultValue={v("estagio", "MVP")}>{ESTAGIOS.map((s) => <option key={s}>{s}</option>)}</select></label>
              <label>Investimento buscado (R$ mil)<input name="ticket" type="number" min={0} defaultValue={v("ticket", 200)} /></label>
              <label>Cidade<input name="cidade" required defaultValue={v("cidade", "Recife")} /></label>
            </div>
            <label>Descrição<textarea name="descricao" rows={3} maxLength={500} defaultValue={v("descricao")} /></label>
            <fieldset><legend>Dados financeiros (confidenciais: só aparecem para conexões aceitas)</legend>
              <div className="grid3">
                <label>MRR<input name="mrr" defaultValue={v("mrr")} /></label>
                <label>Valuation<input name="valuation" defaultValue={v("valuation")} /></label>
                <label>Runway<input name="runway" defaultValue={v("runway")} /></label>
              </div>
            </fieldset>
          </>
        ) : (
          <>
            <label>Cidade<input name="cidade" required defaultValue={v("cidade", "Recife")} /></label>
            <fieldset><legend>Setores de interesse</legend><div className="checks">
              {SETORES.map((s) => <label key={s}><input type="checkbox" name="setores" value={s} defaultChecked={lista("setores").includes(s)} />{s}</label>)}
            </div></fieldset>
            <fieldset><legend>Estágios que apoia</legend><div className="checks">
              {ESTAGIOS.map((s) => <label key={s}><input type="checkbox" name="estagios" value={s} defaultChecked={lista("estagios").includes(s)} />{s}</label>)}
            </div></fieldset>
            {me.role === "investidor" && (
              <div className="grid2">
                <label>Ticket mínimo (R$ mil)<input name="ticket_min" type="number" min={0} defaultValue={v("ticket_min", 50)} /></label>
                <label>Ticket máximo (R$ mil)<input name="ticket_max" type="number" min={0} defaultValue={v("ticket_max", 400)} /></label>
              </div>
            )}
            <label>Bio<textarea name="bio" rows={3} maxLength={500} defaultValue={v("bio")} /></label>
          </>
        )}
        <label>Tags (separadas por vírgula)<input name="tags" defaultValue={lista("tags").join(", ")} placeholder="SaaS, IA, PMEs" /></label>
        {msg && <p className="erro" role="alert">{msg}</p>}
        <button className="btn">Salvar perfil</button>
      </form>

      <section className="panel lgpd">
        <h3>Privacidade e seus dados (LGPD)</h3>
        <p className="small">Você pode baixar uma cópia dos seus dados ou excluir sua conta a qualquer momento.</p>
        <div className="row gap">
          <button className="btn sec" onClick={async () => setExportado(JSON.stringify(await api.exportar(), null, 2))}>Ver meus dados</button>
          {!confirmar
            ? <button className="btn danger" onClick={() => setConfirmar(true)}>Excluir minha conta</button>
            : <><span className="small">Tem certeza? Isso apaga perfil e conexões.</span>
                <button className="btn danger" onClick={async () => { await api.excluirConta(); onExcluido(); }}>Sim, excluir</button>
                <button className="btn ghost dark" onClick={() => setConfirmar(false)}>Cancelar</button></>}
        </div>
        {exportado && <pre className="json">{exportado}</pre>}
      </section>
    </>
  );
}

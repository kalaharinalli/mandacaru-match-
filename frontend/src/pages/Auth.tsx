import { FormEvent, useState } from "react";
import { api, Role, setToken } from "../api";
import { Logo } from "../App";

export default function Auth({ onLogin }: { onLogin: () => void }) {
  const [modo, setModo] = useState<"login" | "cadastro">("login");
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function enviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    setErro(""); setEnviando(true);
    try {
      const r = modo === "login"
        ? await api.login(String(f.get("email")), String(f.get("senha")))
        : await api.register({ email: String(f.get("email")), senha: String(f.get("senha")), nome: String(f.get("nome")),
            role: f.get("role") as Role, aceite_lgpd: f.get("lgpd") === "on" });
      setToken(r.access_token);
      onLogin();
    } catch (err) {
      setErro((err as Error).message);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="auth">
      <div className="authcard">
        <div className="brand dark"><Logo /> Mandacaru Match</div>
        <p className="muted">Conectando startups do Porto Digital a mentores e investidores-anjo do Nordeste.</p>
        <div className="seg" role="tablist">
          <button role="tab" aria-selected={modo === "login"} onClick={() => setModo("login")}>Entrar</button>
          <button role="tab" aria-selected={modo === "cadastro"} onClick={() => setModo("cadastro")}>Criar conta</button>
        </div>
        <form className="form" onSubmit={enviar}>
          {modo === "cadastro" && (
            <>
              <label>Nome<input name="nome" required minLength={2} maxLength={80} /></label>
              <label>Eu sou
                <select name="role" defaultValue="startup">
                  <option value="startup">Startup</option>
                  <option value="investidor">Investidor-anjo</option>
                  <option value="mentor">Mentor</option>
                </select>
              </label>
            </>
          )}
          <label>E-mail<input name="email" type="email" required autoComplete="email" /></label>
          <label>Senha<input name="senha" type="password" required minLength={8} autoComplete={modo === "login" ? "current-password" : "new-password"} /></label>
          {modo === "cadastro" && (
            <label className="check"><input type="checkbox" name="lgpd" required />
              Li e aceito a Política de Privacidade e autorizo o uso dos meus dados para gerar matches (LGPD).</label>
          )}
          {erro && <p className="erro" role="alert">{erro}</p>}
          <button className="btn" disabled={enviando}>{modo === "login" ? "Entrar" : "Criar conta"}</button>
          {modo === "login" && <p className="small">Demonstração: pagafacil@demo.com ou helena@demo.com — senha demo1234</p>}
        </form>
      </div>
    </div>
  );
}

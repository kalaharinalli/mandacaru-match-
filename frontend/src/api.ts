// Cliente HTTP da API. Em dev o Vite faz proxy de /api -> http://localhost:8000
const BASE = import.meta.env.VITE_API_URL ?? "/api";

export type Role = "startup" | "investidor" | "mentor" | "admin";
export interface Me { id: number; email: string; nome: string; role: Role; tem_perfil: boolean }
export interface Startup { id: number; nome: string; setor: string; estagio: string; ticket: number; cidade: string;
  descricao: string; tags: string[]; financeiro: { mrr: string; valuation: string; runway: string } | null }
export interface Apoiador { id: number; nome: string; tipo: Role; cidade: string; setores: string[]; estagios: string[];
  ticket_min: number; ticket_max: number; bio: string; tags: string[] }
export interface Match { score: number; motivos: string[]; perfil: Startup | Apoiador;
  conexao: { id: number; status: string; iniciada_por: string } | null }
export interface Conexao { id: number; startup: string; apoiador: string; iniciada_por: string; status: string;
  mensagem: string; criado_em: string; recebida: boolean }

export const SETORES = ["Fintech", "Healthtech", "Edtech", "Agrotech", "Logística", "Varejo", "Energia", "Economia Criativa"];
export const ESTAGIOS = ["Ideação", "MVP", "Tração", "Escala"];

let token: string | null = sessionStorage.getItem("mm_token");
export const setToken = (t: string | null) => {
  token = t;
  if (t) sessionStorage.setItem("mm_token", t); else sessionStorage.removeItem("mm_token");
};
export const hasToken = () => !!token;

async function req<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = { ...(init.headers as Record<string, string>) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (init.body && typeof init.body === "string") headers["Content-Type"] = "application/json";
  const r = await fetch(BASE + path, { ...init, headers });
  if (r.status === 401) setToken(null);
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    const d = e.detail;
    throw new Error(typeof d === "string" ? d : Array.isArray(d) ? d.map((x: { msg: string }) => x.msg).join("; ") : "Erro na requisição");
  }
  return r.status === 204 ? (undefined as T) : r.json();
}

export const api = {
  login: (email: string, senha: string) =>
    req<{ access_token: string }>("/auth/login", { method: "POST", body: new URLSearchParams({ username: email, password: senha }) }),
  register: (d: { email: string; senha: string; nome: string; role: Role; aceite_lgpd: boolean }) =>
    req<{ access_token: string }>("/auth/register", { method: "POST", body: JSON.stringify(d) }),
  me: () => req<Me>("/auth/me"),
  perfil: () => req<Record<string, unknown>>("/perfil"),
  salvarStartup: (d: object) => req("/perfil/startup", { method: "PUT", body: JSON.stringify(d) }),
  salvarApoiador: (d: object) => req("/perfil/apoiador", { method: "PUT", body: JSON.stringify(d) }),
  exportar: () => req<object>("/perfil/exportar"),
  excluirConta: () => req<void>("/perfil", { method: "DELETE" }),
  matches: (scoreMin = 0) => req<Match[]>(`/matches?score_min=${scoreMin}`),
  conexoes: () => req<Conexao[]>("/conexoes"),
  solicitar: (alvo_id: number, mensagem: string) => req<Conexao>("/conexoes", { method: "POST", body: JSON.stringify({ alvo_id, mensagem }) }),
  responder: (id: number, status: "aceita" | "recusada") => req<Conexao>(`/conexoes/${id}`, { method: "PATCH", body: JSON.stringify({ status }) }),
  painel: () => req<{ startups: number; investidores: number; mentores: number;
    conexoes_por_status: Record<string, number>; startups_por_setor: Record<string, number> }>("/painel"),
};

export const brl = (n: number) => (n >= 1000 ? `R$ ${(n / 1000).toLocaleString("pt-BR")} mi` : `R$ ${n} mil`);

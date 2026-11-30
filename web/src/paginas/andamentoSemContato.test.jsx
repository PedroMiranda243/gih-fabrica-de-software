import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import recarregar from "../recarregar";
import { abrir, amostra } from "../testes/montar";

vi.mock("../recarregar", () => ({ default: vi.fn() }));

const semRede = () => {
  throw new TypeError("Failed to fetch");
};
const emAndamento = (nome, id, extra = {}) => ({ ...amostra(nome), id, situacao: "EM_ANDAMENTO", ...extra });

/*
 * As quatro telas que acompanham uma operação longa (RNF23), cada uma aberta com a
 * operação já em andamento no servidor. `ocupado` é o que a tela mostra enquanto
 * espera, e `livre`, o que volta quando ela deixa de esperar.
 */
const TELAS = [
  {
    rota: "/campanha",
    consulta: "GET /api/otimizacoes/:id",
    operacao: "o cálculo",
    atual: () => emAndamento("GET_api_otimizacoes_execucao_id", 20),
    rotas: (atual) => ({ "GET /api/campanha": { corpo: { ...amostra("GET_api_campanha"), em_andamento: atual } } }),
    ocupado: () => screen.getByRole("button", { name: "Calculando…" }),
    livre: () => screen.getByRole("button", { name: "Calcular plano" }),
  },
  {
    rota: "/benchmark",
    consulta: "GET /api/benchmarks/:id",
    operacao: "o benchmark",
    atual: () => emAndamento("GET_api_benchmarks_execucao_id", 9, { progresso: { passo: 2, total: 12, etapa: "Python" } }),
    rotas: (atual) => ({
      "GET /api/benchmark": { corpo: { ...amostra("GET_api_benchmark"), em_andamento: atual } },
      "GET /api/benchmarks": { corpo: amostra("GET_api_benchmarks") },
    }),
    ocupado: () => screen.getByRole("button", { name: "Benchmark em andamento…" }),
    livre: () => screen.getByRole("button", { name: "Rodar benchmark" }),
  },
  {
    rota: "/modelo",
    consulta: "GET /api/modelo/treinos/:id",
    operacao: "o treino",
    atual: () => emAndamento("GET_api_modelo_treinos_treino_id", 2, { versao: "rede-2", concluido_em: null }),
    rotas: (atual) => ({
      "GET /api/modelo": { corpo: { ...amostra("GET_api_modelo"), em_andamento: atual } },
      "GET /api/modelo/treinos": { corpo: amostra("GET_api_modelo_treinos") },
    }),
    ocupado: () => screen.getByRole("button", { name: "Treinando…" }),
    livre: () => screen.getByRole("button", { name: "Treinar agora" }),
  },
  {
    rota: "/mensagens",
    consulta: "GET /api/mensagens/lotes/:id",
    operacao: "a geração",
    atual: () => emAndamento("GET_api_mensagens_lotes_lote_id", 7, { mensagens: [] }),
    rotas: (atual) => ({
      "GET /api/mensagens/geracao": { corpo: { ...amostra("GET_api_mensagens_geracao"), em_andamento: atual, ultimo: null } },
      "GET /api/categorias": { corpo: amostra("GET_api_categorias") },
      "GET /api/otimizacoes": { corpo: amostra("GET_api_otimizacoes") },
    }),
    ocupado: () => screen.getByRole("heading", { name: "Geração em andamento" }),
    livre: () => screen.getByRole("heading", { name: "Última geração" }),
  },
];

/* Com o servidor fora do ar, a tela dizia "calculando" sem fim e sem aviso. E com a
   operação que o servidor não conhece, ela parava de consultar e continuava dizendo
   o mesmo (#324). */
describe.each(TELAS)("o andamento em $rota, quando a consulta falha (RNF23)", (tela) => {
  beforeEach(() => recarregar.mockClear());

  /* O endereço vai no nome de cada teste: o registro da entrega identifica o teste pelo arquivo e pelo título. */
  it(`sem contato em ${tela.rota}: avisa, diz que a operação pode não ter falhado, e continua esperando`, async () => {
    abrir(tela.rota, { rotas: { ...tela.rotas(tela.atual()), [tela.consulta]: semRede } });

    const titulo = await screen.findByText("Sem contato com o servidor; tentando de novo");
    expect(titulo.closest('[role="status"]')).toHaveTextContent(`Isto não quer dizer que ${tela.operacao} falhou.`);
    expect(tela.ocupado()).toBeInTheDocument();
    /* É aviso, e não erro: nada de vermelho nem de interromper quem usa leitor de tela. */
    expect(titulo.closest(".nota")).toHaveClass("nota--atencao");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it(`o servidor responde com erro em ${tela.rota}: diz que ele não informou o andamento`, async () => {
    abrir(tela.rota, {
      rotas: { ...tela.rotas(tela.atual()), [tela.consulta]: { status: 500, corpo: { erro: "Não foi possível concluir a operação." } } },
    });

    expect(await screen.findByText("O servidor não informou o andamento; tentando de novo")).toBeInTheDocument();
    expect(tela.ocupado()).toBeInTheDocument();
  });

  it(`a operação de ${tela.rota} que o servidor não conhece: para de esperar, e a saída é recarregar`, async () => {
    const usuario = userEvent.setup();
    abrir(tela.rota, {
      rotas: { ...tela.rotas(tela.atual()), [tela.consulta]: { status: 404, corpo: { detail: "Não encontrada." } } },
    });

    const titulo = await screen.findByText("O servidor não encontrou esta operação");
    expect(titulo.closest('[role="status"]')).not.toBeNull();
    expect(tela.livre()).toBeInTheDocument();
    expect(screen.queryByText(/tentando de novo/)).not.toBeInTheDocument();
    await usuario.click(screen.getByRole("button", { name: "Recarregar a página" }));
    expect(recarregar).toHaveBeenCalledTimes(1);
  });
});

describe("quando o contato volta", () => {
  it("o aviso some, e o andamento continua", async () => {
    const [campanha] = TELAS;
    let pedidos = 0;
    abrir(campanha.rota, {
      rotas: {
        ...campanha.rotas(campanha.atual()),
        [campanha.consulta]: () => {
          pedidos += 1;
          return pedidos === 1 ? semRede() : { corpo: campanha.atual() };
        },
      },
    });

    await screen.findByText(/Sem contato com o servidor/);
    await waitFor(() => expect(screen.queryByText(/Sem contato com o servidor/)).not.toBeInTheDocument(), { timeout: 8000 });

    expect(pedidos).toBeGreaterThan(1);
    expect(campanha.ocupado()).toBeInTheDocument();
  }, 15000);
});

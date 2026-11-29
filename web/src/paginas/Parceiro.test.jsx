import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { avisariaAoFechar } from "../testes/preparar";
import { abrir, amostra, endereco } from "../testes/montar";

const DO_PARCEIRO = (extra = {}) => ({
  "GET /api/parceiros/:id": { corpo: amostra("GET_api_parceiros_parceiro_id") },
  "GET /api/parceiros/:id/previsao": { corpo: amostra("GET_api_parceiros_parceiro_id_previsao") },
  "GET /api/parceiros/:id/campanha": { corpo: amostra("GET_api_parceiros_parceiro_id_campanha") },
  "GET /api/parceiros/:id/historico": { corpo: amostra("GET_api_parceiros_parceiro_id_historico") },
  "GET /api/painel/series": { corpo: amostra("GET_api_painel_series") },
  "GET /api/categorias": { corpo: amostra("GET_api_categorias") },
  ...extra,
});

/* RF14 (cadastrar, editar, desativar), RF15 (sugerir a categoria), RF28
   (previsão e risco) e RF50 (histórico do cadastro). */
describe("o cadastro do parceiro", () => {
  it("cadastra um parceiro novo e abre a ficha dele (RF14)", async () => {
    const usuario = userEvent.setup();
    const { corpoDe } = abrir("/parceiros/novo", {
      rotas: DO_PARCEIRO({
        "GET /api/categorias/sugestao": { corpo: { categoria: null } },
        "POST /api/parceiros": { status: 201, corpo: { ...amostra("GET_api_parceiros_parceiro_id"), id: 501, nome: "Padaria Sol" } },
      }),
    });

    await usuario.type(await screen.findByLabelText(/^Nome/), "Padaria Sol");
    await usuario.type(screen.getByLabelText("Contato"), "compras@padariasol.exemplo");
    await usuario.click(screen.getByRole("button", { name: "Cadastrar parceiro" }));

    expect(corpoDe("POST /api/parceiros")).toEqual({ nome: "Padaria Sol", categoria_id: null, status: "ATIVO", contato: "compras@padariasol.exemplo" });
    await waitFor(() => expect(endereco()).toBe("/parceiros/501"));
    expect(await screen.findByText("Parceiro cadastrado.")).toBeInTheDocument();
  });

  it("sugere a categoria pelo nome, como sugestão, e só a usa com o clique da pessoa (RF15)", async () => {
    const usuario = userEvent.setup();
    const { chamadas } = abrir("/parceiros/novo", {
      rotas: DO_PARCEIRO({ "GET /api/categorias/sugestao": { corpo: amostra("GET_api_categorias_sugestao") } }),
    });

    await usuario.type(await screen.findByLabelText(/^Nome/), "Pizzaria do Vale");
    await usuario.tab();

    expect(await screen.findByText(/Pelo nome, parece/)).toHaveTextContent("Pelo nome, parece Pizzaria.");
    expect(chamadas().some((c) => c.startsWith("GET /api/categorias/sugestao") && c.includes("nome=Pizzaria"))).toBe(true);
    expect(screen.getByLabelText("Categoria")).toHaveValue("");
    await usuario.click(screen.getByRole("button", { name: "Usar Pizzaria" }));
    expect(screen.getByLabelText("Categoria")).toHaveValue("3");
  });

  it("edita mandando só o que mudou, e avisa antes de sair com alteração não salva (RF14, H97)", async () => {
    const usuario = userEvent.setup();
    const { corpoDe } = abrir("/parceiros/246", {
      rotas: DO_PARCEIRO({ "PATCH /api/parceiros/:id": { corpo: { ...amostra("GET_api_parceiros_parceiro_id"), contato: "(81) 3000-0000" } } }),
    });

    const contato = await screen.findByLabelText("Contato");
    expect(avisariaAoFechar()).toBe(false);
    await usuario.type(contato, "(81) 3000-0000");
    expect(avisariaAoFechar()).toBe(true);
    await usuario.click(screen.getByRole("button", { name: "Salvar alterações" }));

    expect(await screen.findByText("Alterações salvas.")).toBeInTheDocument();
    expect(corpoDe("PATCH /api/parceiros/246")).toEqual({ contato: "(81) 3000-0000" });
    expect(avisariaAoFechar()).toBe(false);
  });

  describe("a categoria que a importação sugeriu (RF15, RN05, #329)", () => {
    const SUGERIDO = () => ({ ...amostra("GET_api_parceiros_parceiro_id"), origem_categoria: "INFERIDA" });

    it("aparece como não confirmada, e se confirma sem mudar mais nada", async () => {
      const usuario = userEvent.setup();
      const { corpoDe } = abrir("/parceiros/246", {
        rotas: DO_PARCEIRO({
          "GET /api/parceiros/:id": { corpo: SUGERIDO() },
          "PATCH /api/parceiros/:id": { corpo: { ...SUGERIDO(), origem_categoria: "MANUAL" } },
        }),
      });

      expect(await screen.findByLabelText("Categoria")).toHaveAccessibleDescription(/ainda não confirmada/);
      await usuario.click(screen.getByRole("button", { name: "Confirmar a categoria" }));

      expect(await screen.findByText("Categoria confirmada.")).toBeInTheDocument();
      expect(corpoDe("PATCH /api/parceiros/246")).toEqual({ categoria_id: 5 });
      // Confirmada, a tela volta ao normal: sem mudança, não há o que salvar.
      expect(screen.getByRole("button", { name: "Salvar alterações" })).toBeDisabled();
      expect(screen.getByLabelText("Categoria")).not.toHaveAccessibleDescription(/ainda não confirmada/);
    });

    it("com outro campo mudado, o botão salva tudo, e o aviso diz que salvar a confirma", async () => {
      const usuario = userEvent.setup();
      const { corpoDe } = abrir("/parceiros/246", {
        rotas: DO_PARCEIRO({
          "GET /api/parceiros/:id": { corpo: SUGERIDO() },
          "PATCH /api/parceiros/:id": { corpo: { ...SUGERIDO(), origem_categoria: "MANUAL", contato: "(81) 3000-0000" } },
        }),
      });

      await usuario.type(await screen.findByLabelText("Contato"), "(81) 3000-0000");
      expect(screen.getByLabelText("Categoria")).toHaveAccessibleDescription(/salvar o cadastro a confirma/);
      await usuario.click(screen.getByRole("button", { name: "Salvar alterações" }));

      expect(await screen.findByText("Alterações salvas.")).toBeInTheDocument();
      expect(corpoDe("PATCH /api/parceiros/246")).toEqual({ categoria_id: 5, contato: "(81) 3000-0000" });
    });

    it("abrir e sair sem confirmar não é alteração perdida", async () => {
      abrir("/parceiros/246", { rotas: DO_PARCEIRO({ "GET /api/parceiros/:id": { corpo: SUGERIDO() } }) });

      await screen.findByRole("button", { name: "Confirmar a categoria" });
      expect(avisariaAoFechar()).toBe(false);
    });
  });

  it("o histórico recarrega depois de salvar, mesmo quando só o contato mudou (RF50, #330)", async () => {
    const usuario = userEvent.setup();
    let historico = [];
    abrir("/parceiros/246", {
      rotas: DO_PARCEIRO({
        "GET /api/parceiros/:id/historico": () => ({ corpo: historico }),
        "PATCH /api/parceiros/:id": { corpo: { ...amostra("GET_api_parceiros_parceiro_id"), contato: "(81) 3000-0000" } },
      }),
    });
    expect(await screen.findByText(/Nenhuma alteração registrada/)).toBeInTheDocument();

    historico = [{ acao: "PARCEIRO_EDITADO", rotulo: "Cadastro de parceiro editado", resumo: "contato alterado", autor: "Gestora do Laboratório", ocorrido_em: "2026-10-05T12:00:00Z" }];
    await usuario.type(screen.getByLabelText("Contato"), "(81) 3000-0000");
    await usuario.click(screen.getByRole("button", { name: "Salvar alterações" }));

    expect(await screen.findByText("contato alterado")).toBeInTheDocument();
  });

  it("nome repetido vem com o link para o cadastro que já existe", async () => {
    const usuario = userEvent.setup();
    abrir("/parceiros/novo", {
      rotas: DO_PARCEIRO({
        "GET /api/categorias/sugestao": { corpo: { categoria: null } },
        "POST /api/parceiros": { status: 409, corpo: { detail: { erro: "Já existe um parceiro com esse nome.", existente: { id: 246, nome: "Ponto Azul 2" } } } },
      }),
    });

    await usuario.type(await screen.findByLabelText(/^Nome/), "Ponto Azul 2");
    await usuario.click(screen.getByRole("button", { name: "Cadastrar parceiro" }));

    expect(await screen.findByRole("link", { name: "Abrir o cadastro de Ponto Azul 2" })).toHaveAttribute("href", "/parceiros/246");
  });

  it("cria uma categoria sem sair do cadastro, e a criada já fica escolhida (RF14, #269)", async () => {
    const usuario = userEvent.setup();
    const { corpoDe, chamadas } = abrir("/parceiros/novo", {
      rotas: DO_PARCEIRO({
        "GET /api/categorias/sugestao": { corpo: { categoria: null } },
        "POST /api/categorias": { status: 201, corpo: { id: 77, nome: "Doceria", ativa: true } },
      }),
    });

    await usuario.click(await screen.findByRole("button", { name: "Nova categoria" }));
    const campo = screen.getByLabelText(/^Nome da categoria nova/);
    expect(campo).toHaveFocus();
    expect(screen.getByRole("button", { name: "Criar categoria" })).toBeDisabled();
    await usuario.type(campo, "Doceria{Enter}");

    expect(corpoDe("POST /api/categorias")).toEqual({ nome: "Doceria" });
    await waitFor(() => expect(screen.getByLabelText("Categoria")).toHaveValue("77"));
    expect(screen.getByRole("option", { name: "Doceria" })).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Categoria Doceria criada e escolhida.");
    // Criar a categoria não grava o parceiro: o cadastro continua por salvar.
    expect(chamadas().some((c) => c.startsWith("POST /api/parceiros"))).toBe(false);
  });

  it("a categoria com nome repetido é recusada embaixo do campo, e nada é escolhido (#269)", async () => {
    const usuario = userEvent.setup();
    abrir("/parceiros/novo", {
      rotas: DO_PARCEIRO({
        "POST /api/categorias": { status: 409, corpo: { detail: "Já existe uma categoria com o nome 'Pizzaria'." } },
      }),
    });

    await usuario.click(await screen.findByRole("button", { name: "Nova categoria" }));
    await usuario.type(screen.getByLabelText(/^Nome da categoria nova/), "Pizzaria");
    await usuario.click(screen.getByRole("button", { name: "Criar categoria" }));

    const campo = screen.getByLabelText(/^Nome da categoria nova/);
    expect(await screen.findByText("Já existe uma categoria com o nome 'Pizzaria'.")).toBeInTheDocument();
    expect(campo).toHaveAttribute("aria-invalid", "true");
    expect(campo).toHaveAccessibleDescription(/Já existe uma categoria/);
    expect(screen.getByLabelText("Categoria")).toHaveValue("");
  });

  it("Esc fecha a categoria nova sem criar nada (#269)", async () => {
    const usuario = userEvent.setup();
    const { chamadas } = abrir("/parceiros/novo", { rotas: DO_PARCEIRO() });

    await usuario.click(await screen.findByRole("button", { name: "Nova categoria" }));
    await usuario.type(screen.getByLabelText(/^Nome da categoria nova/), "Doceria{Escape}");

    expect(screen.queryByLabelText(/^Nome da categoria nova/)).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Nova categoria" })).toBeInTheDocument();
    expect(chamadas().some((c) => c.startsWith("POST /api/categorias"))).toBe(false);
    // E o foco volta ao botão: ia parar no topo da página, e quem usa o teclado perdia o lugar (#295).
    await waitFor(() => expect(screen.getByRole("button", { name: "Nova categoria" })).toHaveFocus());
  });

  it("Cancelar também devolve o foco ao botão Nova categoria (#295)", async () => {
    const usuario = userEvent.setup();
    abrir("/parceiros/novo", { rotas: DO_PARCEIRO() });

    await usuario.click(await screen.findByRole("button", { name: "Nova categoria" }));
    await usuario.type(screen.getByLabelText(/^Nome da categoria nova/), "Doceria");
    await usuario.click(screen.getByRole("button", { name: "Cancelar" }));

    await waitFor(() => expect(screen.getByRole("button", { name: "Nova categoria" })).toHaveFocus());
  });

  it("mostra a previsão e a chance de queda como estimativa, com a versão do modelo (RF28)", async () => {
    abrir("/parceiros/246", { rotas: DO_PARCEIRO() });

    const previsao = (await screen.findByRole("heading", { name: "Próximo período" })).closest("section");
    await waitFor(() => expect(previsao).toHaveTextContent("84.818"));
    expect(previsao).toHaveTextContent("Estimativa");
    expect(previsao).toHaveTextContent("84.818");
    expect(previsao).toHaveTextContent("24%");
    expect(previsao).toHaveTextContent("rede-1");
  });

  it("sem previsão, diz o porquê que a API mandou, e não mostra zero (RF28)", async () => {
    abrir("/parceiros/246", {
      rotas: DO_PARCEIRO({
        "GET /api/parceiros/:id/previsao": {
          corpo: { disponivel: false, faturamento_previsto: null, probabilidade_queda: null, periodo_base: null, modelo_versao: null, origem: null, gerada_em: null, desatualizada: false, motivo: "Parceiro com histórico curto demais para prever.", ajuda: null },
        },
      }),
    });

    // O motivo vira o título do vazio, e título não leva ponto (#284).
    expect(await screen.findByText("Parceiro com histórico curto demais para prever")).toBeInTheDocument();
  });

  it("o histórico diz o que mudou no cadastro, quem e quando (RF50)", async () => {
    abrir("/parceiros/246", {
      rotas: DO_PARCEIRO({
        "GET /api/parceiros/:id/historico": {
          corpo: [{ acao: "PARCEIRO_EDITADO", rotulo: "Categoria", resumo: "de Lanchonete para Mercado", autor: "Gestora do Laboratório", ocorrido_em: "2026-10-05T12:00:00Z" }],
        },
      }),
    });

    const historico = (await screen.findByRole("heading", { name: "Histórico do cadastro" })).closest("section");
    await waitFor(() => expect(historico).toHaveTextContent("Categoria de Lanchonete para Mercado"));
    expect(historico).toHaveTextContent("Gestora do Laboratório");
  });

  it("desativa com confirmação, em vez de apagar (RF14)", async () => {
    const usuario = userEvent.setup();
    const { corpoDe } = abrir("/parceiros/246", {
      rotas: DO_PARCEIRO({ "PATCH /api/parceiros/:id": { corpo: { ...amostra("GET_api_parceiros_parceiro_id"), ativo: false } } }),
    });

    await usuario.click(await screen.findByRole("button", { name: "Desativar" }));
    expect(screen.getByText(/Desativar Ponto Azul 2\? Ele deixa de entrar nas próximas campanhas\./)).toBeInTheDocument();
    const confirmar = screen.getAllByRole("button", { name: "Desativar" }).at(-1);
    await usuario.click(confirmar);

    await waitFor(() => expect(corpoDe("PATCH /api/parceiros/246")).toEqual({ ativo: false }));
  });

  it("endereço de parceiro que não existe diz isso, e oferece a volta", async () => {
    abrir("/parceiros/99999", { rotas: DO_PARCEIRO({ "GET /api/parceiros/:id": { status: 404, corpo: { detail: "Parceiro não encontrado." } } }) });

    expect(await screen.findByText("Parceiro não encontrado", { selector: "p, h2, h3, strong" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Voltar para a lista" })).toHaveAttribute("href", "/parceiros");
  });
});

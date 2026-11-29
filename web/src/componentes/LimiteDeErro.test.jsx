import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { lazy, Suspense } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import recarregar from "../recarregar";
import { violacoesDaAplicacao } from "../testes/acessibilidade";
import { abrir, amostra } from "../testes/montar";
import LimiteDeErro from "./LimiteDeErro";

vi.mock("../recarregar", () => ({ default: vi.fn() }));

const TITULO = "Esta tela não pôde ser mostrada";

function Quebra() {
  throw new Error("detalhe interno");
}

/* Sem o limite de erro, qualquer tela que quebra deixa a página em branco, sem menu
   e sem explicação (#323). */
describe("o limite de erro", () => {
  beforeEach(() => {
    recarregar.mockClear();
    /* O React escreve no console todo erro que o limite pega. */
    vi.spyOn(console, "error").mockImplementation(() => {});
  });

  it("sem erro, mostra a tela e nada mais", () => {
    render(
      <LimiteDeErro chave="/a">
        <p>A tela</p>
      </LimiteDeErro>,
    );

    expect(screen.getByText("A tela")).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("com erro, explica, não mostra o detalhe interno, e recarrega", async () => {
    const usuario = userEvent.setup();
    render(
      <LimiteDeErro chave="/a">
        <Quebra />
      </LimiteDeErro>,
    );

    const aviso = screen.getByRole("alert");
    expect(aviso).toHaveTextContent(TITULO);
    expect(aviso).toHaveTextContent("O que ainda não tinha sido salvo precisa ser preenchido outra vez.");
    expect(document.body).not.toHaveTextContent("detalhe interno");
    await usuario.click(within(aviso).getByRole("button", { name: "Recarregar a página" }));
    expect(recarregar).toHaveBeenCalledTimes(1);
  });

  it("a tela cujo arquivo não carrega também cai no aviso", async () => {
    const SemArquivo = lazy(() => Promise.reject(new TypeError("Failed to fetch dynamically imported module")));
    render(
      <LimiteDeErro chave="/a">
        <Suspense fallback={<p>Abrindo</p>}>
          <SemArquivo />
        </Suspense>
      </LimiteDeErro>,
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(TITULO);
  });

  it("o aviso fica na mesma tela, e ir para outra tenta de novo", () => {
    const { rerender } = render(
      <LimiteDeErro chave="/a">
        <Quebra />
      </LimiteDeErro>,
    );

    rerender(
      <LimiteDeErro chave="/a">
        <p>A tela</p>
      </LimiteDeErro>,
    );
    expect(screen.getByRole("alert")).toBeInTheDocument();

    rerender(
      <LimiteDeErro chave="/b">
        <p>A tela</p>
      </LimiteDeErro>,
    );
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    expect(screen.getByText("A tela")).toBeInTheDocument();
  });

  it("uma tela que já abre quebrada fica no limite de dentro, e não no de fora", () => {
    const pagina = (chave, tela) => (
      <LimiteDeErro inteira>
        <nav>O menu</nav>
        <LimiteDeErro chave={chave}>{tela}</LimiteDeErro>
      </LimiteDeErro>
    );
    const { rerender } = render(pagina("/a", <p>A tela</p>));

    /* De uma tela boa, e depois de uma quebrada, para outra que quebra ao abrir. */
    rerender(pagina("/b", <Quebra />));
    expect(screen.getByText("O menu")).toBeInTheDocument();
    expect(screen.getAllByRole("alert")).toHaveLength(1);

    rerender(pagina("/c", <Quebra />));
    expect(screen.getByText("O menu")).toBeInTheDocument();
    expect(screen.getAllByRole("alert")).toHaveLength(1);
  });

  it("o de fora é uma página completa, com título e região principal", async () => {
    render(
      <LimiteDeErro inteira>
        <Quebra />
      </LimiteDeErro>,
    );

    expect(within(screen.getByRole("main")).getByRole("heading", { level: 1, name: TITULO })).toBeInTheDocument();
    const daPagina = (await violacoesDaAplicacao(document.body)).filter((v) => !v.startsWith("document-title") && !v.startsWith("html-has-lang"));
    expect(daPagina).toEqual([]);
  });

  it("na aplicação, a tela quebra, o menu continua, e outra tela abre", async () => {
    const usuario = userEvent.setup();
    /* Uma resposta fora do contrato: a linha vazia quebra a tela ao ser desenhada. */
    abrir("/parceiros", {
      rotas: {
        "GET /api/parceiros": { corpo: { ...amostra("GET_api_parceiros"), itens: [null] } },
        "GET /api/categorias": { corpo: amostra("GET_api_categorias") },
        "GET /api/ajuda/regras": { corpo: amostra("GET_api_ajuda_regras") },
      },
    });

    expect(await screen.findByText(TITULO)).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: "Menu principal" })).toBeInTheDocument();
    expect(screen.getAllByRole("main")).toHaveLength(1);

    await usuario.click(screen.getByRole("link", { name: /Ajuda/ }));

    expect(await screen.findByRole("heading", { level: 1, name: "Ajuda" })).toBeInTheDocument();
    expect(screen.queryByText(TITULO)).not.toBeInTheDocument();
  });
});

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import Serie from "./Serie";

const P = (id, inicio, fim, faturamento, pedidos = 100) => ({ periodo: { id, data_inicio: inicio, data_fim: fim }, faturamento, pedidos });
const PONTOS = [
  P(1, "2026-09-07", "2026-09-13", "1000.00"),
  P(2, "2026-09-14", "2026-09-20", "1200.00"),
  P(3, "2026-09-21", "2026-09-27", null, null),
  P(4, "2026-09-28", "2026-10-04", "1500.00"),
];

/* RF19 — a série histórica, da rede ou de um parceiro: um ponto por período, a
   lacuna como lacuna (nulo não é zero) e a estimativa do modelo em tracejado. */
describe("a série histórica (RF19)", () => {
  it("descreve o gráfico em texto: períodos, mínimo, máximo e o último medido", () => {
    render(<Serie pontos={PONTOS} rotulo="Faturamento da rede" />);

    const grafico = screen.getByRole("img");
    expect(grafico).toHaveAccessibleName(/Faturamento da rede: 4 períodos, de 07\/09\/2026 a 04\/10\/2026/);
    expect(grafico).toHaveAccessibleName(/no último período medido, R\$ 1\.500,00/);
  });

  it("o período sem medição interrompe a linha, e não vira zero", () => {
    const { container } = render(<Serie pontos={PONTOS} rotulo="Faturamento da rede" />);

    expect(container.querySelectorAll("polyline.grafico__linha")).toHaveLength(2);
    expect(container.querySelector(".grafico__lacuna")).not.toBeNull();
    expect(screen.getByRole("img")).toHaveAccessibleName(/Há período sem medição, e a linha se interrompe nele\./);
  });

  it("a estimativa entra tracejada, com marcador próprio, e dita como estimativa", () => {
    const { container } = render(<Serie pontos={PONTOS} rotulo="Faturamento da rede" estimativa={{ valor: "1600.00" }} />);

    expect(container.querySelector("line.grafico__linha-est")).not.toBeNull();
    expect(container.querySelector("circle.grafico__estacao-est")).not.toBeNull();
    expect(screen.getByRole("img")).toHaveAccessibleName(/Estimativa do modelo para o próximo período: R\$ 1\.600,00\./);
  });

  it("os números do gráfico ficam a um clique, numa tabela, com a lacuna como travessão", async () => {
    const usuario = userEvent.setup();
    render(<Serie pontos={PONTOS} rotulo="Faturamento da rede" estimativa={{ valor: "1600.00" }} />);

    await usuario.click(screen.getByRole("button", { name: "Ver os números" }));

    const tabela = screen.getByRole("table", { name: "Faturamento da rede, período a período" });
    expect(tabela).toHaveTextContent("21/09/2026 a 27/09/2026—");
    expect(tabela).toHaveTextContent("Próximo período (estimativa do modelo)R$ 1.600,00");
  });

  it("perto de zero, o eixo não passa do zero: faturamento não é negativo (#331)", () => {
    const caindo = [P(1, "2026-09-07", "2026-09-13", "1000.00"), P(2, "2026-09-14", "2026-09-20", "300.00"), P(3, "2026-09-21", "2026-09-27", "0.00", 0)];
    const { container } = render(<Serie pontos={caindo} rotulo="Faturamento do parceiro" />);

    const eixo = [...container.querySelectorAll(".grafico__grade text")].map((t) => t.textContent);
    expect(eixo.length).toBeGreaterThan(2);
    expect(eixo[0]).toBe("0");
    expect(eixo.filter((t) => /^[-−]/.test(t))).toEqual([]);
  });

  it.each([
    ["valores próximos", "1003.15", "1265.03"],
    ["alguns milhares", "3190.74", "4291.72"],
    ["dezenas de milhares", "84310.00", "105200.00"],
    ["milhões", "1802000.00", "1806500.00"],
  ])("as marcas do eixo nunca repetem o texto: %s (#336)", (_, menor, maior) => {
    const pontos = [P(1, "2026-09-07", "2026-09-13", menor), P(2, "2026-09-14", "2026-09-20", maior)];
    const { container } = render(<Serie pontos={pontos} rotulo="Faturamento do parceiro" />);

    const eixo = [...container.querySelectorAll(".grafico__grade text")].map((t) => t.textContent);
    expect(eixo.length).toBeGreaterThan(2);
    expect(new Set(eixo).size).toBe(eixo.length);
  });

  it("o último valor e a estimativa não saem com o mesmo texto quando são diferentes (#336)", () => {
    const pontos = [P(1, "2026-09-07", "2026-09-13", "1003.15"), P(2, "2026-09-14", "2026-09-20", "1151.20")];
    const { container } = render(<Serie pontos={pontos} rotulo="Faturamento do parceiro" estimativa={{ valor: "1222.00" }} />);

    expect(container.querySelector(".grafico__valor-atual")).toHaveTextContent("1,15 mil");
    expect(container.querySelector(".grafico__valor-est")).toHaveTextContent("1,22 mil");
  });

  it("perto da base, o último valor vai para o lado do ponto, e não por cima dele (#338)", () => {
    const desenhar = (...valores) => {
      const pontos = valores.map((v, i) => P(i + 1, `2026-09-${String(7 + i * 7).padStart(2, "0")}`, `2026-09-${String(13 + i * 7).padStart(2, "0")}`, v));
      const { container, unmount } = render(<Serie pontos={pontos} rotulo="Faturamento do parceiro" estimativa={{ valor: "3243.00" }} />);
      const valor = container.querySelector(".grafico__valor-atual");
      const ponto = container.querySelector(".grafico__estacao--atual");
      const r = { ancora: valor.getAttribute("text-anchor"), x: Number(valor.getAttribute("x")), esquerda: Number(ponto.getAttribute("x")) };
      unmount();
      return r;
    };

    const naBase = desenhar("3800.00", "3290.00", "3105.00");
    expect(naBase.ancora).toBe("end");
    expect(naBase.x).toBeLessThan(naBase.esquerda);
    expect(desenhar("3105.00", "3800.00", "3600.00").ancora).toBe("middle");
  });

  it("a faixa de quem começa ou termina sem medição não sai da área do desenho (#338)", () => {
    const pontos = [
      P(1, "2026-09-07", "2026-09-13", null, null),
      P(2, "2026-09-14", "2026-09-20", "1200.00"),
      P(3, "2026-09-21", "2026-09-27", "1300.00"),
      P(4, "2026-09-28", "2026-10-04", null, null),
    ];
    const { container } = render(<Serie pontos={pontos} rotulo="Faturamento do parceiro" />);

    const linha = container.querySelector(".grafico__grade line");
    const [esquerda, direita] = [Number(linha.getAttribute("x1")), Number(linha.getAttribute("x2"))];
    const faixas = [...container.querySelectorAll(".grafico__lacuna")].map((f) => [Number(f.getAttribute("x")), Number(f.getAttribute("width"))]);
    expect(faixas).toHaveLength(2);
    expect(Math.min(...faixas.map(([x]) => x))).toBeGreaterThanOrEqual(esquerda);
    expect(Math.max(...faixas.map(([x, largura]) => x + largura))).toBeLessThanOrEqual(direita);
    expect(Math.min(...faixas.map(([, largura]) => largura))).toBeGreaterThan(4);
  });

  it("com um período só, não desenha linha: diz que a série vem com mais períodos", () => {
    render(<Serie pontos={[PONTOS[0]]} rotulo="Faturamento da rede" />);

    expect(screen.getByText("Sem série para mostrar")).toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });
});

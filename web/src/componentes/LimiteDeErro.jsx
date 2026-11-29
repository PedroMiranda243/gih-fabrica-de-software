/**
 * O limite de erro: quando uma tela quebra ao ser desenhada, ou o arquivo dela não
 * carrega, aparece uma explicação com saída, e não uma página em branco (#323).
 *
 * São dois. O de dentro da casca mantém o menu, e ir para outra tela tenta desenhar
 * de novo (`chave`, o endereço). O de fora (`inteira`) pega o que quebrar antes da
 * casca ou nela própria. O React só oferece isto em componente de classe.
 */
import { Component, useEffect, useRef } from "react";

import recarregar from "../recarregar";
import Icone from "./Icone";

/* Sem link do roteador: o limite de fora fica em volta dele. E recarregar é o que
   resolve quando o arquivo da tela mudou no servidor: o React guarda a falha, e
   desenhar de novo, sem recarregar, falharia do mesmo jeito. */
function TelaQuebrada({ inteira, chave, tentarDeNovo }) {
  /* Guarda onde quebrou: só um endereço **diferente** tenta de novo. Zerar o erro a
     cada mudança de endereço, no próprio limite, não serve: se a tela nova também
     quebra ao abrir, o erro escapa para o limite de fora, e o menu some. */
  const quebrouEm = useRef(chave);
  useEffect(() => {
    if (chave !== quebrouEm.current) tentarDeNovo();
  }, [chave, tentarDeNovo]);

  const Regiao = inteira ? "main" : "div";
  const Titulo = inteira ? "h1" : "p";
  return (
    <Regiao className="pagina pagina--aviso">
      <div className="aviso-pagina" role="alert">
        <Icone nome="erro" className="aviso-pagina__icone aviso-pagina__icone--erro" />
        <Titulo className="aviso-pagina__titulo">Esta tela não pôde ser mostrada</Titulo>
        <p>
          Aconteceu um erro inesperado na interface. Recarregue a página para tentar de novo. O que ainda não tinha sido salvo precisa ser preenchido outra vez.
        </p>
        <button type="button" className="botao botao--primario" onClick={recarregar}>
          Recarregar a página
        </button>
      </div>
    </Regiao>
  );
}

export default class LimiteDeErro extends Component {
  state = { quebrou: false };

  static getDerivedStateFromError() {
    return { quebrou: true };
  }

  tentarDeNovo = () => this.setState({ quebrou: false });

  render() {
    if (!this.state.quebrou) return this.props.children;
    return <TelaQuebrada inteira={this.props.inteira} chave={this.props.chave} tentarDeNovo={this.tentarDeNovo} />;
  }
}

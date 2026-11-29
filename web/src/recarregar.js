/** Recarrega a página. Fica à parte para o teste conferir o clique: o jsdom não deixa trocar `location.reload`. */
export default function recarregar() {
  window.location.reload();
}

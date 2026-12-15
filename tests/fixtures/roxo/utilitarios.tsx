export function Painel({ ativo }) {
  return (
    <section>
      <h2 className="text-purple-600">Resumo</h2>
      <div className="border-l-4 border-purple-600 bg-purple-50 p-4">
        <span className="text-purple-600">128</span>
        <svg className="fill-purple-600" />
      </div>
      <a className="text-purple-600" href="/x">Ver</a>
      <li className={cn("p-2", ativo && "aria-selected:border-l-2 aria-selected:border-purple-600")}>Item</li>
      <div style={{ borderLeft: "4px solid #6d28d9" }}>Nota</div>
    </section>
  );
}

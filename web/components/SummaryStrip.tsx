type Item = {
  label: string;
  value: string | number;
};

export function SummaryStrip({ items }: { items: Item[] }) {
  return (
    <section className="summary-strip">
      {items.map((item) => (
        <div className="summary-item" key={item.label}>
          <span>{item.label}</span>
          <strong>{item.value}</strong>
        </div>
      ))}
    </section>
  );
}

type Status = "Underpriced" | "Fair" | "Overpriced";

function badgeClass(status: Status): string {
  if (status === "Fair") return "badge good";
  if (status === "Underpriced") return "badge warn";
  return "badge bad";
}

export function StatusBadge({ status }: { status: Status }) {
  return <span className={badgeClass(status)}>{status}</span>;
}


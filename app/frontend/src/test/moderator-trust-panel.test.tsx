import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ModeratorTrustPanel } from "../pages/moderator/ModeratorTrustPanel";

const mocks = vi.hoisted(() => ({ api: vi.fn() }));
vi.mock("../shared/api", () => ({ api: mocks.api }));

function renderPanel() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(<QueryClientProvider client={client}><ModeratorTrustPanel /></QueryClientProvider>);
}

describe("ModeratorTrustPanel", () => {
  beforeEach(() => { mocks.api.mockReset(); });

  it("shows both review signals without changing votes", async () => {
    mocks.api.mockImplementation((path: string) => Promise.resolve(path.endsWith("vote-anomalies")
      ? { window_minutes: 10, items: [{ point_id: 7, positive: 9, negative: 1, total: 10, agreement: 0.9, direction: "positive" }] }
      : { window_minutes: 10, items: [{ voter_hash: "a".repeat(64), points: 12, actions: 15 }] }));
    renderPanel();
    expect(await screen.findByText(/Точка №7/)).toHaveTextContent("90%");
    expect(await screen.findByText(/точек 12, действий 15/)).toBeInTheDocument();
    expect(screen.getByText("aaaaaaaaaaaa")).toBeInTheDocument();
    expect(screen.queryByText("a".repeat(64))).not.toBeInTheDocument();
  });

  it("shows empty results", async () => {
    mocks.api.mockResolvedValue({ window_minutes: 10, items: [] });
    renderPanel();
    expect(await screen.findAllByText("Сигналов нет.")).toHaveLength(2);
  });

  it("shows errors independently", async () => {
    mocks.api.mockRejectedValue(new Error("offline"));
    renderPanel();
    expect(await screen.findByText("Не удалось загрузить сигналы по точкам.")).toBeInTheDocument();
    expect(await screen.findByText("Не удалось загрузить активность.")).toBeInTheDocument();
  });
});

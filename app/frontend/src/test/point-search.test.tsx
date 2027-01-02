import { expect, it, vi } from "vitest";
import { renderHook, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { usePoints } from "../entities/point/model/usePoints";
import { api } from "../shared/api";

vi.mock("../shared/api", () => ({ api: vi.fn() }));

it("sends trimmed search and category with the viewport", async () => {
  vi.mocked(api).mockResolvedValue({ items: [], total: 0, limit: 500, offset: 0 });
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const wrapper = ({ children }: { children: React.ReactNode }) =>
    <QueryClientProvider client={client}>{children}</QueryClientProvider>;
  const { result } = renderHook(() => usePoints("1,2,3,4", 5, "  парк  "), { wrapper });
  await waitFor(() => expect(result.current.isSuccess).toBe(true));
  const url = new URL(vi.mocked(api).mock.calls[0][0], "https://example.test");
  expect(url.searchParams.get("q")).toBe("парк");
  expect(url.searchParams.get("category_id")).toBe("5");
});

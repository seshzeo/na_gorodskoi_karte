import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../shared/api";
type Trust = { probability: number; positive_weight: number; negative_weight: number;
  vote_count: number; effective_votes: number; my_vote: -1 | 1 | null };
export function PointTrust({ pointId }: { pointId: number }) {
  const client = useQueryClient();
  const key = ["point-trust", pointId];
  const query = useQuery({ queryKey: key, queryFn: () => api<Trust>(`/points/${pointId}/trust`) });
  const vote = useMutation({
    mutationFn: (value: -1 | 1 | null) => api<Trust>(`/points/${pointId}/vote`, value === null
      ? { method: "DELETE" } : { method: "PUT", body: JSON.stringify({ value }) }),
    onSuccess: data => { client.setQueryData(key, data); },
  });
  const data = query.data;
  if (query.isError) return <p role="alert">Не удалось загрузить оценку доверия.</p>;
  if (!data) return <p>Загрузка оценки…</p>;
  return <section aria-label="Доверие к точке">
    <p>Доверие: {Math.round(data.probability * 100)}% · голосов: {data.vote_count}</p>
    <div className="dialog-footer">
      <button className="button button-secondary" disabled={vote.isPending} aria-pressed={data.my_vote === 1}
        onClick={() => vote.mutate(data.my_vote === 1 ? null : 1)}>Подтверждаю</button>
      <button className="button button-secondary" disabled={vote.isPending} aria-pressed={data.my_vote === -1}
        onClick={() => vote.mutate(data.my_vote === -1 ? null : -1)}>Не подтверждаю</button>
    </div>
    {vote.isError && <p role="alert">Не удалось сохранить голос.</p>}
  </section>;
}

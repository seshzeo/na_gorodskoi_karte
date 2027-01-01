import { useQuery } from "@tanstack/react-query";
import { api } from "../../shared/api";

type Anomaly = { point_id: number; positive: number; negative: number; total: number; agreement: number; direction: "positive" | "negative" };
type Activity = { voter_hash: string; points: number; actions: number };
type Page<T> = { window_minutes: number; items: T[] };

export function ModeratorTrustPanel() {
  const anomalies = useQuery({
    queryKey: ["moderator", "vote-anomalies"],
    queryFn: () => api<Page<Anomaly>>("/moderator/vote-anomalies"),
  });
  const activity = useQuery({
    queryKey: ["moderator", "voter-activity"],
    queryFn: () => api<Page<Activity>>("/moderator/voter-activity"),
  });
  return (
    <section className="auth-panel moderator-points-panel">
      <div className="auth-panel-heading">
        <h2>Проверка голосований</h2>
        <p>Сигналы для ручной проверки, а не доказательство накрутки. Голоса не изменяются автоматически.</p>
      </div>
      <button className="button button-secondary" type="button" disabled={anomalies.isFetching || activity.isFetching}
        onClick={() => { void anomalies.refetch(); void activity.refetch(); }}>Обновить</button>
      <h3>Согласованные голоса по точкам</h3>
      <p>Не менее 10 голосов за 10 минут, согласие от 90%.</p>
      {anomalies.isLoading && <p role="status">Загрузка…</p>}
      {anomalies.isError && <p role="alert" className="form-error">Не удалось загрузить сигналы по точкам.</p>}
      {anomalies.data && (anomalies.data.items.length === 0 ? <p>Сигналов нет.</p> :
        <ul>{anomalies.data.items.map((item) => <li key={item.point_id}>
          Точка №{item.point_id}: +{item.positive} / −{item.negative}, согласие {Math.round(item.agreement * 100)}%
        </li>)}</ul>)}
      <h3>Активность токенов</h3>
      <p>Токены с действиями на 10 и более точках за 10 минут.</p>
      {activity.isLoading && <p role="status">Загрузка…</p>}
      {activity.isError && <p role="alert" className="form-error">Не удалось загрузить активность.</p>}
      {activity.data && (activity.data.items.length === 0 ? <p>Сигналов нет.</p> :
        <ul>{activity.data.items.map((item) => <li key={item.voter_hash}>
          <code>{item.voter_hash.slice(0, 12)}</code>: точек {item.points}, действий {item.actions}
        </li>)}</ul>)}
    </section>
  );
}

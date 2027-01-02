import {useQuery} from "@tanstack/react-query";
import type {Point} from "../../entities";
import {api} from "../../shared/api";

type Coordinates={latitude:number;longitude:number};
type NearbyPoint=Point & {distance_m:number};

export function NearbyPoints({coordinates,onSelect}:{coordinates:Coordinates;onSelect:(point:Point)=>void}){
 const {latitude,longitude}=coordinates;
 const query=useQuery({
  queryKey:["nearby-points",latitude,longitude],
  queryFn:()=>api<NearbyPoint[]>(`/points/nearby?latitude=${latitude}&longitude=${longitude}&radius=3000&limit=50`),
  staleTime:30000,
 });
 return <section className="nearby-list" aria-label="События рядом">
  <strong>Рядом, до 3 км</strong>
  {query.isLoading&&<p>Загрузка…</p>}
  {query.isError&&<p role="alert">Не удалось загрузить точки. <button onClick={()=>void query.refetch()}>Повторить</button></p>}
  {query.isSuccess&&!query.data.length&&<p>Поблизости пока нет точек.</p>}
  {query.data?.map(point=><button key={point.id} className="nearby-item" onClick={()=>onSelect(point)}>
   <span>{point.title}</span><small>{point.distance_m<1000?`${Math.round(point.distance_m)} м`:`${(point.distance_m/1000).toFixed(1)} км`}</small>
  </button>)}
 </section>;
}

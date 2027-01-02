import {expect,it,vi} from "vitest";
import {render,screen,fireEvent,waitFor} from "@testing-library/react";
import {QueryClient,QueryClientProvider} from "@tanstack/react-query";
import {NearbyPoints} from "../features/nearby-points/NearbyPoints";
import {api} from "../shared/api";

vi.mock("../shared/api",()=>({api:vi.fn()}));

it("loads nearby points and selects one",async()=>{
 const point={id:1,title:"Парк",distance_m:120};
 vi.mocked(api).mockResolvedValue([point]);
 const onSelect=vi.fn();
 const client=new QueryClient({defaultOptions:{queries:{retry:false}}});
 render(<QueryClientProvider client={client}><NearbyPoints coordinates={{latitude:55,longitude:37}} onSelect={onSelect}/></QueryClientProvider>);
 const button=await screen.findByRole("button",{name:/Парк/});
 expect(vi.mocked(api).mock.calls[0][0]).toContain("radius=3000");
 fireEvent.click(button);
 expect(onSelect).toHaveBeenCalledWith(point);
 client.clear();
});

it("shows empty results",async()=>{
 vi.mocked(api).mockResolvedValue([]);
 const client=new QueryClient({defaultOptions:{queries:{retry:false}}});
 render(<QueryClientProvider client={client}><NearbyPoints coordinates={{latitude:55,longitude:37}} onSelect={()=>{}}/></QueryClientProvider>);
 await waitFor(()=>expect(screen.getByText("Поблизости пока нет точек.")).toBeTruthy());
 client.clear();
});

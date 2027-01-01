import {expect,it,vi} from "vitest";
import {render,screen,fireEvent,waitFor} from "@testing-library/react";
import {QueryClient,QueryClientProvider} from "@tanstack/react-query";
import {PointTrust} from "../features/point-trust/PointTrust";
import {api} from "../shared/api";

vi.mock("../shared/api",()=>({api:vi.fn()}));
const initial={probability:0.6,positive_weight:1,negative_weight:0,vote_count:1,effective_votes:1,my_vote:1};
function mount(){
 const client=new QueryClient({defaultOptions:{queries:{retry:false},mutations:{retry:false}}});
 render(<QueryClientProvider client={client}><PointTrust pointId={42}/></QueryClientProvider>);
 return client;
}
it("loads trust and toggles an existing vote",async()=>{
 vi.mocked(api).mockReset();
 vi.mocked(api).mockResolvedValueOnce(initial).mockResolvedValueOnce({...initial,my_vote:null});
 const client=mount();
 expect(screen.getByText("Загрузка оценки…")).toBeTruthy();
 const button=await screen.findByRole("button",{name:"Подтверждаю"});
 expect(button).toHaveAttribute("aria-pressed","true");
 fireEvent.click(button);
 await waitFor(()=>expect(button).toHaveAttribute("aria-pressed","false"));
 expect(api).toHaveBeenLastCalledWith("/points/42/vote",{method:"DELETE"});
 client.clear();
});
it("saves a negative vote and handles failure",async()=>{
 vi.mocked(api).mockReset();
 vi.mocked(api).mockResolvedValueOnce({...initial,my_vote:null}).mockRejectedValueOnce(new Error("offline"));
 const client=mount();
 fireEvent.click(await screen.findByRole("button",{name:"Не подтверждаю"}));
 expect(await screen.findByRole("alert")).toHaveTextContent("Не удалось сохранить голос.");
 expect(api).toHaveBeenLastCalledWith("/points/42/vote",{method:"PUT",body:JSON.stringify({value:-1})});
 client.clear();
});
it("shows a load error",async()=>{
 vi.mocked(api).mockReset();
 vi.mocked(api).mockRejectedValueOnce(new Error("offline"));
 const client=mount();
 expect(await screen.findByRole("alert")).toHaveTextContent("Не удалось загрузить оценку доверия.");
 client.clear();
});

import { Sidebar } from "@/components/layout/sidebar";
import { CopilotProvider } from "@/components/copilot/copilot-provider";
import { CopilotSidebar } from "@/components/copilot/copilot-sidebar";
import { CopilotTrigger } from "@/components/copilot/copilot-trigger";

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <CopilotProvider>
      <div className="flex h-screen w-full overflow-hidden">
        <Sidebar />
        <main className="flex min-w-0 flex-1 flex-col overflow-y-auto">{children}</main>
        <CopilotSidebar />
        <CopilotTrigger />
      </div>
    </CopilotProvider>
  );
}

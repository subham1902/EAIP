import { PlatformStatusCard } from "@/components/PlatformStatusCard";

export default function Home() {
  return (
    <main style={{ padding: "2rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>EAIP - Enterprise Console</h1>
      <p>Welcome to the Enterprise Console application.</p>
      <PlatformStatusCard />
    </main>
  );
}

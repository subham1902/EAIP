"use client";

import { useEffect, useState } from "react";

interface PlatformStatus {
  name: string;
  version: string;
  environment: string;
  phase: string;
  plugins: string[];
  capabilities: string[];
  feature_flags: string[];
}

interface HealthReport {
  status: string;
  component: string;
  message: string;
}

export function PlatformStatusCard() {
  const [platform, setPlatform] = useState<PlatformStatus | null>(null);
  const [health, setHealth] = useState<HealthReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [platformRes, healthRes] = await Promise.all([
          fetch("/api/platform"),
          fetch("/api/health"),
        ]);
        if (!platformRes.ok || !healthRes.ok) {
          throw new Error(
            `Platform API returned ${String(platformRes.status)}/${String(healthRes.status)}`,
          );
        }
        const [platformData, healthData] = (await Promise.all([
          platformRes.json(),
          healthRes.json(),
        ])) as [PlatformStatus, HealthReport];

        if (!cancelled) {
          setPlatform(platformData);
          setHealth(healthData);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error ? err.message : "Unable to reach platform API",
          );
        }
      }
    }

    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section aria-label="Platform status" style={{ marginTop: "1.5rem" }}>
      <p>
        <strong>Platform Runtime</strong>
      </p>
      {error ? (
        <p role="status">Platform API unavailable: {error}</p>
      ) : platform && health ? (
        <dl>
          <dt>Service</dt>
          <dd>
            {platform.name} v{platform.version}
          </dd>
          <dt>Phase</dt>
          <dd>{platform.phase}</dd>
          <dt>Health</dt>
          <dd>
            {health.status} ({health.message})
          </dd>
        </dl>
      ) : (
        <p role="status">Checking platform status...</p>
      )}
    </section>
  );
}

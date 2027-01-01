import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  poweredByHeader: false,
  // Keep the repository's approved AGENTS.md and explicit version-change process.
  agentRules: false,
  experimental: { agentUpgrade: false },
};

export default nextConfig;

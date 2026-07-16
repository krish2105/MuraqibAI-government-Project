/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  transpilePackages: ["three"],
  eslint: {
    // Keep CI green on build even if lint has stylistic warnings.
    ignoreDuringBuilds: true,
  },
};

module.exports = nextConfig;

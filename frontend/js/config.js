/**
 * Environment configuration — auto-detects local vs production by hostname.
 *
 * To deploy to your own subdomains, update the production URLs below and
 * push. Vercel redeploys automatically on push; no build step is needed.
 * The placeholder values match the free-tier naming convention used in
 * docs/deployment.md.
 */
const isLocal = ['localhost', '127.0.0.1', '0.0.0.0'].includes(
    window.location.hostname
);

export const CONFIG = {
    API_BASE_URL: isLocal
        ? 'http://localhost:8001/api/v1'
        : 'https://thisskat-api.onrender.com/api/v1',
    STREAMLIT_BASE_URL: isLocal
        ? 'http://localhost:8502'
        : 'https://thisskat.streamlit.app',
};

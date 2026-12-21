// Minimal static server with HTTP Range support (needed for seeking in audio).
// Usage: node scripts/serve.mjs [port]   — add --lan to reach it from your phone on Wi-Fi.
import { createServer } from "node:http";
import { stat, createReadStream } from "node:fs";
import { extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
const port = Number(process.argv.find((a) => /^\d+$/.test(a)) || 5173);
const host = process.argv.includes("--lan") ? "0.0.0.0" : "127.0.0.1";
const types = {
  ".html": "text/html; charset=utf-8", ".json": "application/json", ".js": "text/javascript",
  ".mjs": "text/javascript", ".css": "text/css", ".mp3": "audio/mpeg", ".m4a": "audio/mp4",
  ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
  ".svg": "image/svg+xml", ".webmanifest": "application/manifest+json",
};
// Only these are served; scripts/, .claude/ etc. stay private.
const allowed = (p) => p === "/index.html" || p === "/stories.json" || p === "/manifest.webmanifest" || p === "/robots.txt" ||
  p.startsWith("/recordings/") || p.startsWith("/art/") || p.startsWith("/fonts-test/");

createServer((req, res) => {
  let path = decodeURIComponent(new URL(req.url, "http://x").pathname);
  if (path === "/") path = "/index.html";
  const file = normalize(join(root, path));
  if (!file.startsWith(root) || !allowed(path)) { res.writeHead(404).end("Not found"); return; }
  stat(file, (err, st) => {
    if (err || !st.isFile()) { res.writeHead(404).end("Not found"); return; }
    const headers = { "Content-Type": types[extname(file).toLowerCase()] || "application/octet-stream", "Accept-Ranges": "bytes", "Cache-Control": "no-cache" };
    const m = /bytes=(\d*)-(\d*)/.exec(req.headers.range || "");
    if (m) {
      let start = m[1] ? +m[1] : st.size - +m[2];
      let end = m[1] && m[2] ? +m[2] : st.size - 1;
      if (!m[1]) end = st.size - 1;
      if (start >= st.size || start > end) { res.writeHead(416, { "Content-Range": `bytes */${st.size}` }).end(); return; }
      end = Math.min(end, st.size - 1);
      res.writeHead(206, { ...headers, "Content-Range": `bytes ${start}-${end}/${st.size}`, "Content-Length": end - start + 1 });
      if (req.method === "HEAD") return res.end();
      createReadStream(file, { start, end }).pipe(res);
    } else {
      res.writeHead(200, { ...headers, "Content-Length": st.size });
      if (req.method === "HEAD") return res.end();
      createReadStream(file).pipe(res);
    }
  });
}).listen(port, host, () => console.log(`Story Shelf on http://${host === "0.0.0.0" ? "<this-mac-ip>" : host}:${port}`));

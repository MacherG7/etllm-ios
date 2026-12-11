// Liefert Source, Icon und IPA unter einem geheimen Pfad aus.
// Bindings: FILES (KV), PATH_TOKEN und UPLOAD_KEY (Secrets).
const NOT_FOUND = () => new Response("Not found", { status: 404 });

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    const authorized = request.headers.get("Authorization") === `Bearer ${env.UPLOAD_KEY}`;

    const upload = pathname.match(/^\/upload\/([A-Za-z0-9._-]+)$/);
    if (upload && request.method === "PUT") {
      if (!authorized) return NOT_FOUND();
      await env.FILES.put(upload[1], await request.arrayBuffer());
      return new Response("ok");
    }
    if (pathname === "/prune" && request.method === "POST") {
      if (!authorized) return NOT_FOUND();
      return prune(env, (await request.json()).keep);
    }

    const [, token, file] = pathname.split("/");
    if (token !== env.PATH_TOKEN || !["GET", "HEAD"].includes(request.method)) return NOT_FOUND();

    if (file === "source.json") return serve(env, "source", "application/json; charset=utf-8");
    if (file === "icon.png") return serve(env, "icon", "image/png");

    const ipa = file?.match(/^etLLM-([0-9.]+)\.ipa$/);
    if (!ipa) return NOT_FOUND();
    const manifest = await env.FILES.get(`ipa-${ipa[1]}`, "json");
    if (!manifest) return NOT_FOUND();
    const headers = {
      "Content-Type": "application/octet-stream",
      "Content-Length": String(manifest.size),
      "Content-Disposition": `attachment; filename="${file}"`,
    };
    if (request.method === "HEAD") return new Response(null, { headers });

    const { readable, writable } = new FixedLengthStream(manifest.size);
    ctx.waitUntil(
      (async () => {
        for (const part of manifest.parts) {
          const body = await env.FILES.get(part, "stream");
          await body.pipeTo(writable, { preventClose: true });
        }
        await writable.close();
      })(),
    );
    return new Response(readable, { headers });
  },
};

async function serve(env, key, type) {
  const body = await env.FILES.get(key, "stream");
  if (!body) return NOT_FOUND();
  return new Response(body, { headers: { "Content-Type": type, "Cache-Control": "no-cache" } });
}

// Behält nur die neuesten `keep` Versionen im Speicher.
async function prune(env, keep = 2) {
  const { keys } = await env.FILES.list({ prefix: "ipa-" });
  const versionOf = (name) => name.split("-")[1];
  const versions = [...new Set(keys.map((k) => versionOf(k.name)))].sort((a, b) =>
    b.localeCompare(a, undefined, { numeric: true }),
  );
  const old = new Set(versions.slice(Math.max(keep, 1)));
  await Promise.all(keys.filter((k) => old.has(versionOf(k.name))).map((k) => env.FILES.delete(k.name)));
  return new Response("ok");
}

// Min Kriger — envio dos avisos (Web Push), 22-12-2026.
// Chamada de minuto a minuto pelo push_tick (pg_cron + pg_net). Envia o que está na fila e já passou da hora.
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });

Deno.serve(async () => {
  const { data: cfg, error: ce } = await sb.from("push_cfg").select("k,v");
  if (ce) return new Response("cfg: " + ce.message, { status: 500 });
  const c: Record<string, string> = {};
  (cfg || []).forEach((r: { k: string; v: string }) => (c[r.k] = r.v));
  if (!c.vapid_pub || !c.vapid_priv || c.vapid_priv.startsWith("<")) return new Response("sem chaves", { status: 500 });
  webpush.setVapidDetails("mailto:suporte@minkriger.com", c.vapid_pub, c.vapid_priv);

  const { data: fila } = await sb.from("push_fila").select("id,uid,tag,txt").eq("sent", false).lte("at", new Date().toISOString()).order("at").limit(200);
  if (!fila || !fila.length) return new Response("0");
  await sb.from("push_fila").update({ sent: true }).in("id", fila.map((f: { id: number }) => f.id));

  const uids = [...new Set(fila.map((f: { uid: string }) => f.uid))];
  const { data: subs } = await sb.from("push_subs").select("ep,uid,sub,lang,off").in("uid", uids);
  // 23-12-2026: cada aparelho pode desligar tipos de aviso (off): mis, saq, train, raid, tomb (tag "p:<tipo>"), w, r, h (1.ª letra da tag)
  const kind = (tag: string) => (tag.startsWith("p:") ? tag.slice(2).split(":")[0] : tag.split(":")[0]);
  let ok = 0, bad = 0;
  const mortos: string[] = [];
  await Promise.all(fila.flatMap((f: { uid: string; tag: string; txt: { pt: string[]; en: string[] } }) =>
    (subs || []).filter((s: { uid: string; off?: string[] }) => s.uid === f.uid && !(s.off || []).includes(kind(f.tag))).map(async (s: { ep: string; sub: unknown; lang: string }) => {
      try {
        await webpush.sendNotification(s.sub as webpush.PushSubscription, JSON.stringify({ pt: f.txt.pt, en: f.txt.en, lang: s.lang, tag: f.tag }), { TTL: 3600 });
        ok++;
      } catch (e) {
        bad++;
        const st = (e as { statusCode?: number }).statusCode;
        if (st === 404 || st === 410) mortos.push(s.ep);
      }
    })));
  if (mortos.length) await sb.from("push_subs").delete().in("ep", mortos);
  return new Response(JSON.stringify({ fila: fila.length, ok, bad }), { headers: { "Content-Type": "application/json" } });
});

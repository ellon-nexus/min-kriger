/* Min Kriger — contas e base de dados fora da Claude (Supabase). 30-11-2026
   Fora da página da Claude, o jogo usa isto em vez de claude.use("db") e claude.use("user").
   A base de dados imita a da Claude: documentos guardados por caminho (ver supabase/esquema.sql). */
(function () {
  "use strict";
  var SB_URL = "https://pftadbudnhjomkiynyrj.supabase.co";
  var SB_KEY = "sb_publishable_XDHYeBovXxIWF6ibVavdKg_2PTHqxLh"; // chave pública ("publishable"): pode estar no site
  var GAME_URL = location.origin + location.pathname.replace(/[^/]*$/, "");

  var ok = !!(window.supabase && SB_URL.indexOf("http") === 0 && SB_KEY.length > 20);
  var sb = ok ? window.supabase.createClient(SB_URL, SB_KEY, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true } }) : null;
  var session = null, ready;
  ready = sb ? sb.auth.getSession().then(function (r) { session = r && r.data ? r.data.session : null; return session; }).catch(function () { return null; }) : Promise.resolve(null);
  if (sb) sb.auth.onAuthStateChange(function (ev, s) { session = s; });

  function en() { try { return localStorage.getItem("minkriger-v1-lang") === "en"; } catch (e) { return false; } }
  function L(pt, e) { return en() ? e : pt; }

  /* ---------- base de dados com a forma da da Claude ---------- */
  function col(path) { return path.replace(/\/[^/]+$/, ""); }
  function snap(path, data) { return { id: path.split("/").pop(), exists: !!data, data: function () { return data ? JSON.parse(JSON.stringify(data)) : null; } }; }
  function chk(r) { if (r.error) throw r.error; return r.data; }
  function docRef(path) {
    return {
      id: path.split("/").pop(),
      get: function () { return sb.from("docs").select("data").eq("path", path).maybeSingle().then(function (r) { var d = chk(r); return snap(path, d ? d.data : null); }); },
      set: function (data) { return sb.from("docs").upsert({ path: path, col: col(path), data: data }, { onConflict: "path" }).then(chk); },
      delete: function () { return sb.from("docs").delete().eq("path", path).then(chk); }
    };
  }
  function query(c, ord, lim) {
    return {
      orderBy: function (f, dir) { return query(c, [f, dir], lim); },
      limit: function (n) { return query(c, ord, n); },
      doc: function (id) { return docRef(c + "/" + id); },
      get: function () {
        var q = sb.from("docs").select("path,data").eq("col", c);
        if (ord) q = ord[0] === "lvl" ? q.order("lvl", { ascending: ord[1] !== "desc", nullsFirst: false }) : q.order("updated_at", { ascending: false });
        if (lim) q = q.limit(lim);
        return q.then(function (r) { var rows = chk(r) || []; return { docs: rows.map(function (x) { return snap(x.path, x.data); }) }; });
      }
    };
  }
  var DB = { doc: docRef, collection: function (c) { return query(c, null, 0); } };

  function use(name) {
    return ready.then(function (s) {
      if (!s) return null;
      if (name === "db") return DB;
      if (name === "user") return { id: function () { return Promise.resolve(s.user.id); }, email: s.user.email };
      return null;
    });
  }

  /* ---------- janela de entrar / sair ---------- */
  var CSS = ".mksb{position:fixed;inset:0;z-index:9999;background:rgba(5,3,2,.72);display:flex;align-items:center;justify-content:center;padding:14px;font:16px/1.5 Georgia,serif;color:#efe3cc}" +
    ".mksb .bx{width:min(400px,100%);background:linear-gradient(#2a1c13,#1e140d);border:2px solid #7a5c2e;border-radius:10px;padding:20px 20px 16px;box-shadow:0 10px 40px #000}" +
    ".mksb h2{margin:0 0 12px;text-align:center;color:#e0b45a;font:700 20px Grenze,Georgia,serif;letter-spacing:.05em}" +
    ".mksb label{display:block;margin:10px 0 4px;color:#e0b45a;font-size:14px}" +
    ".mksb input{width:100%;box-sizing:border-box;background:#140d08;color:#efe3cc;border:1px solid #7a5c2e;border-radius:6px;padding:10px;font:inherit}" +
    ".mksb button{width:100%;margin-top:12px;padding:11px;border-radius:7px;border:1px solid #8a6528;background:linear-gradient(#e7c071,#b8873a);color:#2a1a08;font:700 16px Grenze,Georgia,serif;cursor:pointer}" +
    ".mksb button.sec{background:#2a1c13;color:#e0b45a}.mksb .msg{min-height:1.2em;margin-top:10px;font-size:14px;text-align:center}.mksb .msg.err{color:#e06060}.mksb .msg.ok{color:#7fd36a}" +
    ".mksb .lk{display:flex;justify-content:space-between;margin-top:12px;font-size:14px}.mksb a{color:#e0b45a;cursor:pointer}";
  function el(h) { var d = document.createElement("div"); d.innerHTML = h; return d.firstChild; }
  function close() { var m = document.getElementById("mksb"); if (m) m.remove(); }
  function openLogin(opt) {
    opt = opt || {};
    if (!sb) { alert(L("As contas ainda não estão ligadas neste endereço.", "Accounts are not connected on this address yet.")); return; }
    close();
    if (!document.getElementById("mksb-css")) { var st = document.createElement("style"); st.id = "mksb-css"; st.textContent = CSS; document.head.appendChild(st); }
    var m;
    if (session) {
      m = el('<div class="mksb" id="mksb"><div class="bx"><h2>' + L("A tua conta", "Your account") + '</h2><p style="text-align:center;margin:0">' + L("Sessão iniciada como", "Signed in as") + '<br><b>' + String(session.user.email).replace(/[<>&]/g, "") + '</b></p>' +
        '<p style="text-align:center;font-size:14px;color:#b3a184">' + L("O teu progresso é guardado na nuvem.", "Your progress is saved in the cloud.") + '</p>' +
        '<button id="mksb-out" class="sec">' + L("Terminar sessão", "Sign out") + '</button><button id="mksb-x">' + L("Fechar", "Close") + '</button></div></div>');
      document.body.appendChild(m);
      m.querySelector("#mksb-out").onclick = function () { sb.auth.signOut().then(function () { try { localStorage.removeItem("minkriger-v1"); } catch (e) {} location.reload(); }); /* o kriger fica na conta; este aparelho fica limpo para outra pessoa */ };
    } else {
      m = el('<div class="mksb" id="mksb"><div class="bx"><h2>' + L("Entrar", "Sign in") + '</h2>' +
        '<label for="mksb-e">Email</label><input id="mksb-e" type="email" autocomplete="email">' +
        '<label for="mksb-p">' + L("Palavra-passe", "Password") + '</label><input id="mksb-p" type="password" autocomplete="current-password">' +
        '<button id="mksb-in">' + L("Entrar", "Sign in") + '</button><div class="msg" id="mksb-m"></div>' +
        '<div class="lk"><a href="registo.html">' + L("Criar conta", "Create account") + '</a><a id="mksb-f">' + L("Esqueci-me da palavra-passe", "Forgot password") + '</a></div>' +
        (opt.force ? '' : '<button id="mksb-x" class="sec">' + L("Fechar", "Close") + '</button>') + '</div></div>');
      document.body.appendChild(m);
      var msg = function (t, good) { var e = m.querySelector("#mksb-m"); e.textContent = t; e.className = "msg " + (good ? "ok" : "err"); };
      m.querySelector("#mksb-in").onclick = function () {
        var e = m.querySelector("#mksb-e").value.trim(), p = m.querySelector("#mksb-p").value;
        if (!e || !p) return msg(L("Escreve o email e a palavra-passe.", "Enter your email and password."));
        msg(L("A entrar…", "Signing in…"), true);
        sb.auth.signInWithPassword({ email: e, password: p }).then(function (r) {
          if (r.error) return msg(/banned/i.test(r.error.message) ? L("Esta conta está bloqueada, porque cada pessoa só pode ter uma. Se achas que é engano, escreve para suporte@minkriger.com.", "This account is blocked, because each person may have only one. If you think this is a mistake, write to suporte@minkriger.com.") : /confirm/i.test(r.error.message) ? L("Ainda não confirmaste o email. Vê a tua caixa de correio.", "You haven't confirmed your email yet. Check your inbox.") : L("Email ou palavra-passe errados.", "Wrong email or password."));
          location.reload();
        });
      };
      m.querySelector("#mksb-f").onclick = function () {
        var e = m.querySelector("#mksb-e").value.trim();
        if (!e) return msg(L("Escreve primeiro o teu email.", "Enter your email first."));
        sb.auth.resetPasswordForEmail(e, { redirectTo: GAME_URL + "registo.html?nova=1" }).then(function (r) {
          msg(r.error ? L("Não consegui enviar o email agora.", "Could not send the email right now.") : L("Enviámos-te um email para mudares a palavra-passe.", "We sent you an email to change your password."), !r.error);
        });
      };
    }
    var bx = m.querySelector("#mksb-x"); if (bx) bx.onclick = close;
    if (!opt.force) m.addEventListener("click", function (e) { if (e.target === m) close(); });
  }

  function signUp(email, password, meta) {
    if (!sb) return Promise.resolve({ error: { message: "offline" } });
    return sb.auth.signUp({ email: email, password: password, options: { data: meta || {}, emailRedirectTo: GAME_URL } });
  }
  function updatePassword(p) { return sb ? sb.auth.updateUser({ password: p }) : Promise.resolve({ error: { message: "offline" } }); }

  /* ---------- mercado negro (4-12-2026): tabela public.mercado e funções mk_* (ver supabase/mercado.sql) ---------- */
  var MK = {
    rpc: function (fn, args) { return sb.rpc(fn, args || {}).then(chk); },
    ativos: function () { return sb.from("mercado").select("*").eq("estado", "ativo").gt("expira", new Date().toISOString()).order("criado", { ascending: false }).limit(300).then(chk); },
    hgProt: function () { return sb.from("hg_prot").select("uid,ate").gt("ate", new Date().toISOString()).limit(500).then(chk); },
    hgMine: function (uid) { return sb.from("hg_golpes").select("id,atk_nm,ganhou,pts,rel,t").eq("alvo", uid).eq("aplicado", false).order("t", { ascending: false }).limit(30).then(chk); },
    psub: function (o) { return sb.from("push_subs").upsert(o).then(chk); },
    poff: function (off) { return sb.from("push_subs").update({ off: off }).neq("ep", "").then(chk); },
    punsub: function (ep) { return sb.from("push_subs").delete().eq("ep", ep).then(chk); },
    meus: function (uid) { return sb.from("mercado").select("*").or("vendedor.eq." + uid + ",comprador.eq." + uid).order("criado", { ascending: false }).limit(200).then(chk); }
  };

  window.MKSB = { on: !!sb, ready: ready, use: use, openLogin: openLogin, signUp: signUp, updatePassword: updatePassword, session: function () { return session; }, mk: sb ? MK : null, signOut: function () { return sb ? sb.auth.signOut({ scope: "local" }).catch(function () {}) : Promise.resolve(); } };
})();

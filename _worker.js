export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "amy-acker-archive.pages.dev" || url.hostname === "amy.qqbot2145.eu.cc") {
      url.hostname = "amy.19761205.best";
      url.protocol = "https:";
      return new Response(null, {status:301,headers:{"Location":url.href,"Cache-Control":"public, max-age=3600"}});
    }
    if (url.pathname === "/googlebcded55ca2881030.html") {
      url.pathname = "/googlebcded55ca2881030";
      request = new Request(url.href,request);
    }
    // Serve the same list to readers and crawlers, including before JS runs.
    const limits = {"all-interviews":42,"chronology":42,"videos":21,"library":34,"captions":33,"interviews":37,"james-interviews":5,"timeline":37,"james-timeline":5,"interviews-angel":3,"interviews-poi":11,"interviews-other":23};
    const match = url.pathname.match(/^\/(en\/)?([a-z-]+)\/(?:page\/(\d+)\/?)?$/);
    if (match && Object.hasOwn(limits,match[2]) && (request.method === "GET" || request.method === "HEAD")) {
      const raw = match[3] || url.searchParams.get("page");
      if (raw !== null) {
        const page = /^\d+$/.test(raw) ? Math.max(1,Math.min(limits[match[2]],Number(raw))) : 1;
        const filtered = ["p","q","work","state","year","source","id","video"].some(k=>url.searchParams.has(k));
        if (match[3] || (!filtered && (page === 1 || raw !== String(page)))) {
          url.pathname = "/" + (match[1] || "") + match[2] + "/";
          if (page === 1) url.searchParams.delete("page");
          else url.searchParams.set("page",String(page));
          return Response.redirect(url.href,302);
        }
        if (!filtered && page > 1) {
          url.pathname += "page/" + page + "/";
          url.search = "";
          request = new Request(url.href,request);
        }
      }
    }
    const res = await env.ASSETS.fetch(request);
    const headers = new Headers(res.headers);
    headers.set("X-Content-Type-Options","nosniff");
    headers.set("Referrer-Policy","strict-origin-when-cross-origin");
    if (url.hostname.endsWith(".pages.dev")) headers.set("X-Robots-Tag","noindex, nofollow");
    return new Response(res.body,{status:res.status,statusText:res.statusText,headers});
  }
};

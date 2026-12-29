// Keep the original entry point. The service and guide pages share one renderer.
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import fs from "node:fs";
import path from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));
const services = JSON.parse(fs.readFileSync(path.join(root, "tools/services.json"), "utf8"));
execFileSync("python3", ["tools/build_seo_landings.py"], { cwd: root, stdio: "inherit" });

function esc(value) {
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function redirectPage(service) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="robots" content="noindex, follow" />
  <title>${esc(service.en.title)} | Globos Holdings</title>
  <meta http-equiv="refresh" content="0; url=../en/capabilities/${service.slug}.html" />
  <script>
    const language = localStorage.getItem('globos-language') === 'ko' ? 'ko' : 'en';
    window.location.replace('../' + language + '/capabilities/${service.slug}.html');
  </script>
</head>
<body>
  <p>Redirecting to <a href="../en/capabilities/${service.slug}.html">${esc(service.en.title)}</a>.</p>
</body>
</html>
`;
}

for (const service of services) {
  fs.writeFileSync(path.join(root, "capabilities", service.slug + ".html"), redirectPage(service));
}

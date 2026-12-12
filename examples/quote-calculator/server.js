const http = require("node:http");

const rate = 60;
const port = Number(process.env.PORT || 8080);
const host = process.env.HOST || "0.0.0.0";

http.createServer((request, response) => {
  const [path, query] = request.url.split("?", 2);
  if (path !== "/") {
    response.writeHead(404).end("Not found");
    return;
  }
  const hours = Number(new URLSearchParams(query).get("hours") ?? "8");
  if (!Number.isInteger(hours) || hours < 1 || hours > 1000) {
    response.writeHead(400).end("Enter 1 to 1000 whole hours.");
    return;
  }
  response.writeHead(200, {"Content-Type":"text/html; charset=utf-8"});
  response.end(`<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quote calculator</title>
<style>
  body { background:#f4f4fd; color:#181635; margin:0; font:18px/1.5 system-ui }
  main { margin:10vh auto; width:min(86%,460px) }
  h1 { margin:10px 0 24px; letter-spacing:-.045em; line-height:1.1 }
  form { background:white; padding:24px; border:1px solid #d9d9f0; border-radius:14px }
  input,button { padding:10px; font:inherit; border:1px solid #d9d9f0; border-radius:6px; margin:8px 0 }
  input { width:90px }
  button { background:#4d45c3; color:white; cursor:pointer }
  output { display:block; font-size:34px; font-weight:650; color:#4d45c3 }
</style>
<main>
  <small>SALES / SAMPLE PROJECT</small>
  <h1>Quote calculator</h1>
  <form>
    <label for="hours">Hours at €${rate} per hour</label><br>
    <input required id="hours" name="hours" type="number" min="1" max="1000" value="${hours}">
    <button>Calculate</button>
    <output>Total €${hours * rate}</output>
  </form>
  <p>Example only. No quotes are saved.</p>
</main>
</html>`);
}).listen(port, host);

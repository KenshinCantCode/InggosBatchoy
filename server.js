const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 3000;
const rootDir = __dirname;
const contentFilePath = path.join(rootDir, 'data', 'content.json');

const defaultContent = {
  storyTitle: "From a small pushcart to a La Paz icon",
  storyParagraphs: [
    "Bar-oy is simply meatballs dipped in a homemade sauce which, in 1920, gave Domingo Lorada, then 21 years old, the idea of combining it into a tasty dish. Thereafter, Inggo’s Batchoy was sold along the sidewalk of Luna Street in La Paz.",
    "Lorada continued selling his batchoy during World War II and later moved to the La Paz Market, where he improved its quality and taste. There is no doubt that La Paz became famous because of batchoy, now known not only locally but all over the Philippines.",
    "Helpers eventually started putting up their own batchoy businesses, and others followed suit. However, Inggo’s Batchoy remains a well-visited stall inside the La Paz Market. Two of his five children continued to preserve the memory of Tatay Inggo: Adelaida L. Prado and Virgilia L. Guillergan (Mujeres Notes Special Issue, December 2, 1954).",
    "In 1984, the Iloilo Chamber of Commerce and Industry and the Real Estate Builders and Subdivision Owners Association awarded a trophy to Domingo Lorada as an Outstanding Pioneer in Batchoy Food Products.",
    "Presently, Inggo’s Original La Paz Batchoy Since 1920 is located at Magsaysay Village, La Paz, Iloilo City (at the back of Iloilo Sports Complex), under the management of Raul L. Guillergan, the first grandson of Domingo and son of Virgilia, his youngest child.",
    "Inggo’s serves three varieties of batchoy: miki, miswa, and bihon, best paired with puto or bread."
  ],
  menuItems: [
    {
      tag: 'Signature',
      title: 'Pork Batchoy',
      description: 'Meko/Miswa/Biho/Sotanghon',
      price: 'Special ₱80 | Super ₱100 | Extra ₱120 | Grande ₱140'
    },
    {
      tag: 'Premium',
      title: 'Beef Batchoy',
      description: 'Meko/Miswa/Biho/Sotanghon',
      price: 'Special ₱100 | Super ₱120 | Extra ₱140 | Grande ₱150'
    },
    {
      tag: 'Add-Ons',
      title: 'Extra Toppings',
      description: 'Fresh Egg ₱15 | Extra Garlic ₱15 | Extra Chicharon ₱15 | Puto ₱20 | Pandesai ₱15',
      price: ''
    }
  ]
};

function loadContent() {
  try {
    const raw = fs.readFileSync(contentFilePath, 'utf8');
    return JSON.parse(raw);
  } catch (error) {
    return defaultContent;
  }
}

function saveContent(content) {
  fs.mkdirSync(path.dirname(contentFilePath), { recursive: true });
  fs.writeFileSync(contentFilePath, JSON.stringify(content, null, 2));
}

function sendJson(res, statusCode, payload) {
  res.writeHead(statusCode, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(payload));
}

function getMimeType(filePath) {
  const extension = path.extname(filePath).toLowerCase();
  switch (extension) {
    case '.html':
      return 'text/html; charset=utf-8';
    case '.css':
      return 'text/css; charset=utf-8';
    case '.js':
      return 'application/javascript; charset=utf-8';
    case '.json':
      return 'application/json; charset=utf-8';
    case '.jpg':
    case '.jpeg':
      return 'image/jpeg';
    case '.png':
      return 'image/png';
    case '.svg':
      return 'image/svg+xml';
    case '.ico':
      return 'image/x-icon';
    default:
      return 'application/octet-stream';
  }
}

function serveStaticFile(res, requestPath) {
  const safePath = path.normalize(requestPath).replace(/^([.][/\\])+/, '');
  const filePath = path.join(rootDir, safePath);

  if (!filePath.startsWith(rootDir)) {
    res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Forbidden');
    return;
  }

  fs.readFile(filePath, (error, data) => {
    if (error) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Not found');
      return;
    }

    res.writeHead(200, { 'Content-Type': getMimeType(filePath) });
    res.end(data);
  });
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
  const pathname = url.pathname;

  if (pathname === '/api/content' && req.method === 'GET') {
    sendJson(res, 200, loadContent());
    return;
  }

  if (pathname === '/api/content' && req.method === 'POST') {
    let body = '';
    req.on('data', (chunk) => {
      body += chunk;
    });
    req.on('end', () => {
      try {
        const incoming = JSON.parse(body || '{}');
        const nextContent = {
          ...loadContent(),
          ...incoming,
          menuItems: incoming.menuItems || loadContent().menuItems,
          storyParagraphs: incoming.storyParagraphs || loadContent().storyParagraphs
        };
        saveContent(nextContent);
        sendJson(res, 200, { success: true, content: nextContent });
      } catch (error) {
        sendJson(res, 400, { success: false, message: 'Invalid JSON payload' });
      }
    });
    return;
  }

  if (pathname === '/admin' || pathname === '/admin.html') {
    serveStaticFile(res, 'admin.html');
    return;
  }

  if (pathname === '/' || pathname === '/index.html') {
    serveStaticFile(res, 'index.html');
    return;
  }

  if (pathname === '/api/health') {
    sendJson(res, 200, { status: 'ok' });
    return;
  }

  const requestedFile = pathname === '/' ? 'index.html' : pathname.replace(/^\//, '');
  serveStaticFile(res, requestedFile);
});

server.listen(PORT, () => {
  console.log(`Backend running at http://localhost:${PORT}`);
});

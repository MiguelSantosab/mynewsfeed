// Service Worker básico para permitir a instalação da PWA
self.addEventListener('install', (e) => {
    console.log('[Service Worker] Instalado');
});

self.addEventListener('fetch', (e) => {
    // Intercetor vazio apenas para cumprir os requisitos de instalação
});
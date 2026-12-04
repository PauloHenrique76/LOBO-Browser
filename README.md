# LOBO Browser
PHC Especialistas Soft — navegador experimental 1.0.3-alpha.
Android: System WebView, HTTPS obrigatório, cookies de terceiros bloqueados, limpeza de sessão em melhor esforço. Não é modo anônimo garantido. APK de debug para teste, não distribuição definitiva.
Windows: Qt WebEngine/Chromium. Consulte Actions para compilar e baixar os artefatos. Não é VPN nem antivírus. 

## Candidata de segurança 1.0.3-alpha
Windows: navegação HTTP bloqueada inclusive em redirecionamentos e frames; HTTPS não garante que o site seja legítimo. Android: WebView recriada ao limpar a sessão, limpeza de autenticação HTTP e preferências SSL, bloqueio de autofill e solicitação de teclado sem aprendizagem personalizada. A limpeza ainda é em melhor esforço, especialmente após encerramento forçado. Sem auditoria independente ou validação completa em aparelhos reais. Não divulgar como versão final.

# LOBO Browser
PHC Especialistas Soft — navegador experimental 2.0-alpha.
Android: System WebView, HTTPS obrigatório, cookies de terceiros bloqueados, limpeza de sessão em melhor esforço. Não é modo anônimo garantido. APK de debug para teste, não distribuição definitiva.
Windows: Qt WebEngine/Chromium. Consulte Actions para compilar e baixar os artefatos. Não é VPN nem antivírus. 

## Candidata de segurança 2.0-alpha
Windows: navegação HTTP bloqueada inclusive em redirecionamentos e frames; HTTPS não garante que o site seja legítimo. Android: WebView recriada ao limpar a sessão, limpeza de autenticação HTTP e preferências SSL, bloqueio de autofill e solicitação de teclado sem aprendizagem personalizada. A limpeza ainda é em melhor esforço, especialmente após encerramento forçado. Sem auditoria independente ou validação completa em aparelhos reais. Não divulgar como versão final.

## Assinatura e validação da distribuição
O fluxo android-signing.yml verifica a assinatura de teste com apksigner e gera SHA-256. A assinatura release só é executada explicitamente com a chave privada do proprietário, armazenada em GitHub Actions Secrets: LOBO_ANDROID_KEYSTORE_BASE64, LOBO_ANDROID_KEYSTORE_PASSWORD, LOBO_ANDROID_KEY_ALIAS, LOBO_ANDROID_KEY_PASSWORD e LOBO_ANDROID_CERT_SHA256. A chave nunca deve entrar no repositório ou no chat. O certificado gerado deve corresponder ao fingerprint esperado; o artefato release não é publicado automaticamente. O APK debug anterior pode exigir desinstalação para migrar para uma chave release diferente (perda de dados locais); testar antes. Para Windows, validar Authenticode com certificado de assinatura de código e carimbo de tempo de confiança antes de distribuição definitiva. Ainda são necessários testes reais, revisão das licenças e auditoria independente. Não declarar versão estável sem evidências.

## LOBO Browser 2.0 Alpha — 05/12/2026
Criador: Paulo Henrique Cardoso — PHC Especialistas Soft. Pré-lançamento em atualização. Não é versão estável, certificada ou auditada de forma independente. A publicação automatizada exige builds Android e Windows e revisão Python aprovados no mesmo commit.

## 2.1 Alpha — início local e privacidade
Página inicial sem rede, anúncios ou scripts externos; pesquisa externa somente ao digitar. Filtro local de domínios conhecidos de publicidade e rastreamento em subrecursos, ligado por padrão, com opção de desligar para compatibilidade. Não bloqueia todos os anúncios (incluindo conteúdo patrocinado servido pelo próprio site) nem todo rastreamento; requisições por service workers Android podem escapar do filtro. Android limpa sessão em melhor esforço ao voltar ao início, limpar, sair normalmente e iniciar; Windows usa perfil em memória e permite reiniciar a sessão. Não garante anonimato, apagamento forense ou limpeza de registros externos. Downloads explícitos no Windows permanecem no disco. Assinaturas definitivas, auditoria independente e testes reais ainda pendentes.

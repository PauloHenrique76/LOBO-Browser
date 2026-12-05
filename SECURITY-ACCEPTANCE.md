# LOBO Browser 2.0 — critérios de aceitação
Criador: Paulo Henrique Cardoso / PHC Especialistas Soft.

## Assinaturas de produção
- Android: configurar a chave de distribuição persistente do proprietário e guardar cópia segura offline. Usar os cinco Actions Secrets documentados no README e a variável LOBO_ENABLE_ANDROID_RELEASE_SIGNING=true somente após configurar e revisar a chave. Não reutilizar a chave debug. Conferir fingerprint e continuidade de atualização; uma chave diferente pode exigir desinstalação.
- Windows: certificado de assinatura de código reconhecido pelo Windows. O fluxo windows-signing.yml suporta certificado exportável PFX quando permitido pelo emissor; certificados protegidos por token/HSM exigem integração própria do emissor. Para PFX, configurar LOBO_WINDOWS_PFX_BASE64, LOBO_WINDOWS_PFX_PASSWORD, LOBO_WINDOWS_CERT_SHA256 como Secrets e LOBO_ENABLE_WINDOWS_RELEASE_SIGNING=true como variável de opt-in. Verificar Authenticode e carimbo de tempo.
- Não enviar chaves, PFX, senhas ou tokens por chat. Não publicar segredos no Git.
- Os workflows desta branch verificam configuração e geram artefatos não publicados; para novos disparos por push após configurar credenciais, alterar o respectivo workflow revisado na branch security/2.0-signing. Workflow dispatch depende da disponibilidade na branch padrão.

## Auditoria
- CI: lint Android release, compilação, Bandit (achados de média/alta gravidade e confiança), pip-audit, testes de política de navegação e smoke test Windows.
- Revisar CVEs do motor Qt/Chromium e WebView efetivamente instalado, avisos do lint e licenças dos componentes empacotados. Análise automática não comprova ausência de vulnerabilidades.
- Auditoria independente: avaliação por profissional externo, com escopo, versão/commit, evidências, achados e reteste. Não declarar concluída sem relatório.

## Testes físicos do proprietário
1. Android: instalar com Play Protect ativo, abrir, testar HTTPS, navegação e limpeza, bloquear HTTP, validar rejeição de certificados inválidos em ambiente de teste autorizado, confirmar fechamento/reabertura e ausência de dados de sessão conforme limitações do WebView.
2. Windows: extrair todo o ZIP; verificar assinatura do EXE e hash do pacote, abrir, testar abas, voltar/avançar, bloqueio HTTP, limpeza, downloads e fechamento.
3. Registrar modelo, versão do sistema, versão do navegador, resultados, falhas e logs sem dados pessoais.
4. Não testar com operações bancárias reais ou dados confidenciais.

Aprovação de CI não substitui testes físicos, revisão de licenças ou auditoria independente. Não substituir o pré-lançamento já publicado sem nova versão e evidências.
